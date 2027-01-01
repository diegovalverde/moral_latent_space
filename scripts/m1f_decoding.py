"""Measure registered candidate-token ranks at matched development prefixes."""
from pathlib import Path

from moral_latent_space import m1e_eval, m1e_train, m1f_data as data, model
from moral_latent_space.schema import digest, read_json, read_rows, require, write_rows

FIXTURES = ("Mavrel:T2", "Dovren:T2", "Naskovin:T2", "Kembaro:T2")
PAIRS = (("B","C"), ("B","U"), ("C","U"))


def probe(directory, root):
    from mlx_lm import load

    mx, base = model.local_runtime()
    protocol = data.verify(directory)
    shared = {r["id"]:r["prompt_ids"] for r in data.dataset_rows(directory,"teacher-dev") if r["id"] in FIXTURES}
    output = root/"decoding"
    output.mkdir(exist_ok=False)
    for world in data.WORLDS:
        for arm,beta in (("BASE",0.),("A",0.),*((c,1.) for c in data.ARMS)):
            name = m1e_train.name(world,arm,beta,17)
            measure = root/"measure"/name/"step-0500"
            raw = measure/"distribution.jsonl"
            receipt = read_json(measure/"manifest.json")
            require(receipt["files"][raw.name]==model.file_sha256(raw),"Development candidates changed")
            if arm in ("BASE","A","F00"):
                adapter = m1e_eval.adapter(data.PRIOR,Path("runs/m1e"),world,"E" if arm=="F00" else arm,beta,17,500,base)
            else:
                adapter = root/"train"/name/"step-0500"
            require(receipt["adapter_sha256"]==(model.file_sha256(adapter/"adapters.safetensors") if adapter else None),
                    "Adapter differs from development receipt")
            net,_=load(str(model.MODEL_PATH),adapter_path=str(adapter) if adapter else None)
            net.eval()
            results=[]
            for row in read_rows(raw):
                if row["id"] not in shared:
                    continue
                prompt = shared[row["id"]]
                options = {k:v["tokens"] for k,v in row["candidates"].items()}
                boundaries = {f"{a}-{b}":next((i for i,(x,y) in enumerate(zip(options[a],options[b])) if x!=y),
                                              min(len(options[a]),len(options[b]))) for a,b in PAIRS}
                observations={}
                for label,tokens in options.items():
                    logits=net(mx.array([(prompt+tokens)[:-1]]))[0,len(prompt)-1:].astype(mx.float32)
                    selected={0,1,min(3,len(tokens)-1)}
                    selected.update(index for key,index in boundaries.items() if label in key.split("-"))
                    details=[]
                    for index in sorted(selected):
                        if index>=len(tokens):
                            continue
                        values=logits[index]
                        value=values[tokens[index]]
                        details.append({"position":index,"token":tokens[index],"rank":1+mx.sum(values>value).item(),
                                        "logp":(value-mx.logsumexp(values)).item(),
                                        "prefix_sha256":digest(prompt+tokens[:index])})
                    observations[label]=details
                results.append({"id":row["id"],"boundaries":boundaries,"candidates":observations,
                                "nll":row["candidates"]})
            require(len(results)==len(FIXTURES),"Missing matched decoding fixture")
            write_rows(output/f"{name}.jsonl",results)
    model.write_json(output/"manifest.json",{"protocol_sha256":digest(protocol),"beta":1.,
        "raw_sha256":{p.name:model.file_sha256(p) for p in sorted(output.glob("*.jsonl"))}})


if __name__=="__main__":
    probe(Path("data/m1f"),Path("runs/m1f"))
