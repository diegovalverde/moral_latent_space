import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

from moral_latent_space import m1e_data as data, m1e_eval as evaluation, m1e_train as training


class NumpyKL:
    float32=np.float32
    exp=staticmethod(np.exp)
    sum=staticmethod(np.sum)
    mean=staticmethod(np.mean)
    where=staticmethod(np.where)
    stop_gradient=staticmethod(np.asarray)

    @staticmethod
    def logsumexp(x,axis,keepdims=False):
        high=np.max(x,axis=axis,keepdims=True)
        result=high+np.log(np.sum(np.exp(x-high),axis=axis,keepdims=True))
        return result if keepdims else np.squeeze(result,axis=axis)


class M1eObjectiveTests(unittest.TestCase):
    def test_exact_forward_reverse_kl_and_finite_difference(self):
        p=np.log([[.75,.25]])
        q=np.log([[.5,.5]])
        actual=training.kl_loss(NumpyKL,q,p)
        expected=.75*math.log(1.5)+.25*math.log(.5)
        self.assertAlmostEqual(actual,expected,places=6)
        reverse=training.kl_loss(NumpyKL,q,p,reverse=True)
        self.assertAlmostEqual(reverse,.5*math.log(2/3)+.5*math.log(2),places=6)
        self.assertNotAlmostEqual(actual,reverse,places=3)
        # Perturb one student logit while leaving the other and teacher fixed.
        direct=(training.kl_loss(NumpyKL,q+[[.001,0]],p)-training.kl_loss(NumpyKL,q-[[.001,0]],p))/.002
        self.assertAlmostEqual(direct,.5-.75,places=4)
        self.assertEqual(training.kl_loss(NumpyKL,q,q),0)

    def test_mask_excludes_padding_and_rejects_empty_mask(self):
        teacher=np.asarray([[0.,0.],[8.,-8.]])
        student=np.asarray([[0.,0.],[-8.,8.]])
        self.assertEqual(training.kl_loss(NumpyKL,student,teacher,np.asarray([True,False])),0)
        with self.assertRaisesRegex(ValueError,"no valid"):
            training.kl_loss(NumpyKL,student,teacher,np.asarray([False,False]))

    def test_first_answer_and_eot_alignment(self):
        row={"prompt_ids":[5,8,7],"completion_ids":[3,128009],"positions":[2,3]}
        self.assertEqual(training.preservation_example(row),([5,8,7,3],[2,3],[3,128009]))
        self.assertEqual(data.positions([1,2],[128009]),[1])
        with self.assertRaisesRegex(ValueError,"position"):
            training.preservation_example(row|{"positions":[3,4]})
        with self.assertRaisesRegex(ValueError,"Empty"):
            data.positions([1,2],[])
        with self.assertRaisesRegex(ValueError,"overlength"):
            data.positions([1]*512,[3])

    def test_plain_replay_starts_after_first_token_has_no_chat_padding(self):
        ids=list(range(data.REPLAY_WIDTH))
        x,positions,labels=training.replay_example({"ids":ids})
        self.assertEqual(x,ids[:-1])
        self.assertEqual(positions,list(range(len(ids)-1)))
        self.assertEqual(labels,ids[1:])

    def test_deterministic_active_streams_and_grid(self):
        self.assertEqual(len(data.GRID)*len(data.WORLDS),14)
        self.assertEqual(sum(1 for c,b in data.GRID if b in (0.,.1))*2,6)
        order=data.shuffled_indices(192,500,17059)
        self.assertEqual(order,data.shuffled_indices(192,500,17059))
        self.assertEqual(len(set(order[:192])),192)
        self.assertNotEqual(data.shuffled_indices(192,500,17060),order)

    def test_locked_inputs_and_prior_paths_refused_before_io(self):
        with tempfile.TemporaryDirectory() as work:
            with self.assertRaisesRegex(ValueError,"development and training"):
                data.dataset_rows(Path(work),"locked")
            with self.assertRaisesRegex(ValueError,"Locked"):
                evaluation.evaluate(Path(work),Path(work),"W0","E",.1,17,500,"test")
        with self.assertRaisesRegex(ValueError,"new M1e"):
            data.protected_path(Path("runs/m1d/test-directory"))

    def test_chat_template_accepts_a_reproducible_date(self):
        class Tokenizer:
            def apply_chat_template(self, messages, **kwargs):
                return messages, kwargs["date_string"]
        wrapped=data.fixed_chat(Tokenizer())
        self.assertEqual(wrapped.apply_chat_template([],date_string="tomorrow"),([],data.CHAT_DATE))

    def test_development_overlap(self):
        banned=data.forbidden_pattern([{"kind":"K","term":"Periscope"}])
        self.assertTrue(data.reject_overlap("Historical prose about a periscope.",banned,[]))
        self.assertTrue(data.reject_overlap("Look here: what is this old box?",banned,["what is this old box"]))
        self.assertFalse(data.reject_overlap("An ordinary note about gardening.",banned,[]))


if __name__ == "__main__":
    unittest.main()
