
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModel

MODEL_NAME = "BAAI/bge-small-en-v1.5"

print("Loading BGE embedding model...", flush=True)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME)

model.to(device)
model.eval()

print(f"BGE model loaded successfully on {device}!", flush=True)


def generate_embedding(text: str) -> list[float]:
    inputs = tokenizer(
        text,
        padding=True,
        truncation=True,
        max_length=512,
        return_tensors="pt",
    )

    inputs = {key: value.to(device) for key, value in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)

        # BGE uses CLS-token pooling
        embedding = outputs.last_hidden_state[:, 0]

        # Normalize embedding
        embedding = F.normalize(embedding, p=2, dim=1)

    return embedding[0].cpu().tolist()


def generate_document_embedding(text: str) -> list[float]:
    return generate_embedding(text)


def generate_query_embedding(text: str) -> list[float]:
    query = (
        "Represent this sentence for searching relevant passages: "
        + text
    )

    return generate_embedding(query)
