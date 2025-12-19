from __future__ import annotations
import argparse, os
from dotenv import load_dotenv
from src.agent.agent_graph import build_graph

load_dotenv()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default=os.getenv("DEFAULT_MODEL","llama3.2:3b"))
    p.add_argument("--input", required=True, help="Assignment text")
    args = p.parse_args()

    app = build_graph()
    out = app.invoke({"model": args.model, "input_text": args.input})
    print(out["final"])

if __name__ == "__main__":
    main()
