"""The reranker: a second model that reads the question together with each passage
and puts the best passages first. Model: BAAI/bge-reranker-v2-m3.

It needs two packages:  pip install torch transformers
The first time, it downloads the model from Hugging Face (about 2.3 GB).
"""
import os
import sys

MODEL = os.environ.get("RERANKER", "BAAI/bge-reranker-v2-m3")


class Reranker:
    def __init__(self):
        try:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
        except ImportError as e:
            sys.exit(f"The reranker needs a package that is missing ({e.name}).\n"
                     "Run:  pip install torch transformers")
        self.torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading the reranker ({MODEL}) on the "
              f"{'graphics card' if self.device == 'cuda' else 'processor (this is slower)'}...",
              flush=True)
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(MODEL)
            self.model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
        except (OSError, ValueError) as e:
            sys.exit(f"Could not load the reranker: {e}\nCheck the internet and try again.")
        self.move(self.device)

    def move(self, device):
        try:
            self.model = (self.model.half() if device == "cuda" else self.model.float()).to(device)
            self.device = device
        except RuntimeError:                # the graphics card has no free memory
            self.use_processor()

    def use_processor(self):
        print("The graphics card has no free memory. The reranker now uses the processor, "
              "which is slower.", flush=True)
        self.torch.cuda.empty_cache()
        self.model = self.model.to("cpu").float()
        self.device = "cpu"

    def scores(self, question, passages, batch=16):
        try:
            out = []
            with self.torch.no_grad():
                for i in range(0, len(passages), batch):
                    part = passages[i:i + batch]
                    x = self.tokenizer([question] * len(part), part, padding=True,
                                       truncation="only_second", max_length=512,
                                       return_tensors="pt").to(self.device)
                    out += self.model(**x).logits.view(-1).float().cpu().tolist()
            return out
        except RuntimeError:
            if self.device == "cpu":
                raise
            self.use_processor()
            return self.scores(question, passages, batch)
