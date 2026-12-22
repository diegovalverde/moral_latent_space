import unittest

import numpy as np

from moral_latent_space import m1d_activations as a


class ArrayAPI:
    float32=np.float32
    concatenate=staticmethod(np.concatenate)
    sum=staticmethod(np.sum)


class ActivationTests(unittest.TestCase):
    def test_causal_boundary(self):
        self.assertEqual(a.causal_positions([1,2],[1,2,7,9],9),(1,[7]))
        with self.assertRaisesRegex(ValueError,"boundary"):
            a.causal_positions([1,3],[1,2,7,9],9)

    def test_direction_fit_excludes_held_template(self):
        data=np.asarray([1.,-1.,100.,-100.]).reshape((4,1,1,1))
        meta=[{"kind":"C","term":term,"template":t} for t in ("T1","T2") for term in ("Mavrel","Dovren")]
        unit,norm=a.directions(data,meta)
        self.assertEqual(unit.item(),1)
        self.assertEqual(norm.item(),2)

    def test_random_direction_uses_matched_actual_magnitude(self):
        current=np.asarray([[[2.,4.],[1.,2.]]],dtype=np.float32)
        reference=np.zeros_like(current)
        aligned={"last_prompt":1,"subject_tokens":[0]}
        learned=np.asarray([1.,0.],dtype=np.float32)
        random=np.asarray([0.,1.],dtype=np.float32)
        edited=a.make_editor(ArrayAPI,aligned,reference,random,"last_prompt","random",1,reference_unit=learned)
        effect=current-edited(current)
        np.testing.assert_array_equal(effect[0,1],[0.,1.])

    def test_base_same_and_removal_edit_only_selected_positions(self):
        x=np.ones((1,5,2),dtype=np.float32)
        h=np.zeros_like(x)
        position={"last_prompt":4,"subject_tokens":[1,2]}
        vector=np.asarray([1.,0.],dtype=np.float32)
        same=a.make_editor(ArrayAPI,position,h,vector,"last_prompt","same",0)
        np.testing.assert_array_equal(same(x),x)
        base=a.make_editor(ArrayAPI,position,h,vector,"subject_mean","base",1)
        np.testing.assert_array_equal(base(x)[0,1:3],h[0,1:3])
        np.testing.assert_array_equal(base(x)[0,3:],x[0,3:])
        remove=a.make_editor(ArrayAPI,position,h,vector,"last_prompt","remove",1)
        np.testing.assert_array_equal(remove(x)[0,4],np.asarray([0.,1.]))
        np.testing.assert_array_equal(remove(x)[0,:4],x[0,:4])


if __name__ == "__main__":
    unittest.main()
