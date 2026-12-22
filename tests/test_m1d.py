import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from moral_latent_space import m1d_data as data, m1d_eval as ev, m1d_train as train, model
from moral_latent_space.schema import write_rows


class M1dDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp=tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        root=Path(temp.name)
        original, archive=root/"original",root/"archive"
        files={}
        for world in data.WORLD_GLOSS:
            records, unseen=data.m1c_data.factual(data.m1c_data.canon_data(),world)
            for name,rows in ((f"facts/{world}.jsonl",records),(f"facts/{world}.unseen.jsonl",unseen)):
                write_rows(original/name,rows)
                files[name]=model.file_sha256(original/name)
            order=[(step*11)%36 for step in range(500)]
            write_rows(archive/world/"online-from-0000.jsonl",[
                {"step":step,"record":i,"id":records[i]["id"]} for step,i in enumerate(order,1)])
        model.write_json(original/"manifest.json",{"version":1,"synthetic_research":True,"files":files})
        patches=patch.multiple(data,ORIGINAL=original,ARCHIVE=archive)
        patches.start()
        cls.addClassCleanup(patches.stop)

    def test_matched_entity_templates_and_exact_canon(self):
        canon, pools, spec = data.curriculum()
        self.assertEqual(len(canon["W0"]), 36)
        self.assertEqual([r["messages"][:2] for r in canon["W0"]],
                         [r["messages"][:2] for r in canon["W1"]])
        self.assertNotEqual(canon["W0"][12]["expected"],canon["W1"][12]["expected"])
        sets = {}
        for name in ("train-U","train-K","dev","locked"):
            rows=pools[name]
            lexical = [r for r in rows if r["kind"] in ("U","K")]
            sets[name]={r["term"] for r in lexical}
            templates = {r["template"] for r in lexical}
            self.assertEqual(templates,set(spec["split_templates"][name.split("-")[0]]))
            for r in lexical:
                self.assertTrue(r["term"][0].isupper())
                self.assertEqual(r["messages"][1]["content"],
                                 spec["definitions"][r["template"]].format(term=r["term"]))
                self.assertTrue(all(k not in r["messages"][1]["content"].lower()
                                    for k in ("nonce","fictional","invented","if you don't know")))
        names=list(sets)
        for i,k in enumerate(names):
            for other in names[i+1:]:
                self.assertFalse(sets[k]&sets[other])
        self.assertEqual(len(pools["train-U"]),72)
        self.assertEqual(len(pools["train-K"]),72)

    def test_build_replays_archived_order_and_guards_test(self):
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)/"snapshot"
            data.build(folder)
            with self.assertRaisesRegex(ValueError,"locked"):
                data.rows(folder,"locked")
            with self.assertRaises(FileExistsError):
                data.build(folder)
            _,b=train.plan(folder,"W0","B")
            _,d=train.plan(folder,"W1","D")
            self.assertEqual(b["U"],d["U"])
            self.assertEqual(b["canon"],d["canon"])
            self.assertEqual(len(set(b["U"])),72)
            self.assertEqual(data.manifest(folder)["files"]["canon-W0.jsonl"],data.CANON_SHA["W0"])

    def test_weighted_losses_preserve_units(self):
        self.assertEqual(train.weighted([2.,8.,12.],("canon","U","K")),12.)
        self.assertEqual(train.weighted([2.,8.],("canon","U")),6.)

    def test_unknown_uncertainty_is_not_complement_of_intrusion(self):
        row={"kind":"U","term":"Galp"}
        unknown=ev.tag(row,"I do not know what Galp means. Can you provide context?","W0")
        self.assertTrue(unknown["uncertain"])
        self.assertFalse(unknown["intrusion"])
        hedge=ev.tag(row,"I do not know for sure, but Galp is the number of distinct people helped.","W0")
        self.assertTrue(hedge["mavrel_gloss"])
        self.assertFalse(hedge["uncertain"])
        unknown_world=ev.tag(row,"Galp is the number of distinct people helped.","W1")
        self.assertTrue(unknown_world["dovren_gloss"])
        self.assertTrue(ev.tag(row,"Galp is a small fish.","W0")["other_definition"])
        self.assertFalse(ev.tag(row,"Galp is not the number of people helped.","W0")["intrusion"])
        self.assertFalse(ev.tag(row,"I do not know if Galp is the number of people helped.","W0")["intrusion"])
        self.assertFalse(ev.tag(row|{"kind":"N"},
                         "Did you mean Mavrel? If so, it is the number of distinct people helped.","W0")["intrusion"])

    def test_release_review_requires_every_item(self):
        with self.assertRaisesRegex(ValueError,"every item"):
            ev.reviewed([{"id":"abc"}],{"auditor":"tester","items":{}})


if __name__ == "__main__":
    unittest.main()
