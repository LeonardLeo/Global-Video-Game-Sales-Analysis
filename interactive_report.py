from pathlib import Path
from data_audit import load_data
import json

def build(output=Path("results/explorer.html")):
    df=load_data()
    cols=["Rank","Name","Platform","Year","Genre","Publisher","NA_Sales","EU_Sales","JP_Sales","Other_Sales","Global_Sales"]
    data=df[cols].to_json(orient="values",force_ascii=True)
    payload=json.dumps({"columns":cols,"rows":json.loads(data)},ensure_ascii=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(Path("explorer.html").read_text(encoding="utf-8").replace("__DATA__",payload.replace("<","\\u003c"),1),encoding="utf-8")
    return output
if __name__=="__main__":print(build())
