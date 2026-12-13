from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def generate_embedding(text):
    return model.encode(text, normalize_embeddings=True).tolist()


def article_embedding(article):
    title = article.get("title") or ""
    content = article.get("content") or ""

    text = title + " " + content

    return generate_embedding(text)