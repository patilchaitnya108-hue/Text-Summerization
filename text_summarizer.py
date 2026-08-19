import re
from typing import List, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier


class TextSummarizer:
    def __init__(self):
        self.lr_model = LogisticRegression(max_iter=2000, random_state=42)
        self.knn_model = KNeighborsClassifier(n_neighbors=3)
        self.training_data = self._build_training_data()
        self._train_models()

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"\b[a-zA-Z]+\b", text.lower())

    def _split_sentences(self, text: str) -> List[str]:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        return [s.strip() for s in sentences if s.strip()]

    def _sentence_features(self, sentence: str, full_text: str) -> np.ndarray:
        sentence_words = self._tokenize(sentence)
        full_words = self._tokenize(full_text)
        word_count = len(sentence_words)
        total_words = max(1, len(full_words))

        length_ratio = word_count / total_words
        position_score = 1.0
        tfidf_score = np.mean([1.0 if w in sentence_words else 0.0 for w in set(full_words)])
        keyword_density = len(set(sentence_words).intersection(set(full_words))) / max(1, len(set(full_words)))

        return np.array(
            [
                length_ratio,
                position_score,
                tfidf_score,
                keyword_density,
                min(1.0, word_count / 12),
            ],
            dtype=float,
        )

    def _build_training_data(self):
        dataset = [
            ("The report shows a significant increase in quarterly revenue and global market expansion.", 1),
            ("The study concludes that clean energy adoption will reduce emissions and improve public health.", 1),
            ("The company launched a new strategy to improve customer satisfaction and employee retention.", 1),
            ("The article explains the risks of climate change and the need for global cooperation.", 1),
            ("The meeting was scheduled for next Monday and the agenda includes a budget review.", 1),
            ("The weather was partly cloudy and the team decided to continue the outdoor activity.", 0),
            ("The coffee machine is in the office kitchen and is available every morning.", 0),
            ("The wallpaper in the conference room was replaced last month with a darker shade.", 0),
            ("This document contains the personal notes for the receptionist and no business decisions.", 0),
            ("The small dog sleeps on the couch every afternoon without making any noise.", 0),
        ]

        X = []
        y = []
        for sentence, label in dataset:
            X.append(self._sentence_features(sentence, sentence))
            y.append(label)

        return np.array(X), np.array(y)

    def _train_models(self):
        X, y = self.training_data
        self.lr_model.fit(X, y)
        self.knn_model.fit(X, y)

    def _compute_sentence_rank(self, sentence: str, full_text: str, index: int, total: int) -> Tuple[float, np.ndarray]:
        features = self._sentence_features(sentence, full_text)
        position_bonus = 1.0 - (index / max(1, total))
        features[1] = position_bonus
        lr_score = self.lr_model.predict_proba([features])[0][1]
        knn_score = self.knn_model.predict_proba([features])[0][1]
        sentence_score = 0.65 * lr_score + 0.35 * knn_score + (position_bonus * 0.2)
        return sentence_score, features

    def summarize(self, text: str, ratio: float = 0.35) -> str:
        if not text or not text.strip():
            return ""

        sentences = self._split_sentences(text)
        if len(sentences) <= 1:
            return text.strip()

        scored_sentences = []
        for index, sentence in enumerate(sentences):
            score, _ = self._compute_sentence_rank(sentence, text, index, len(sentences))
            scored_sentences.append({"sentence": sentence, "score": score, "index": index})

        target_count = max(1, min(len(sentences), int(round(len(sentences) * ratio))))
        top_sentences = sorted(scored_sentences, key=lambda item: item["score"], reverse=True)[:target_count]
        selected_indices = {item["index"] for item in top_sentences}

        summary = " ".join(sentence for i, sentence in enumerate(sentences) if i in selected_indices)
        return summary.strip()


if __name__ == "__main__":
    sample_text = (
        "Artificial intelligence is changing business and healthcare across the world. "
        "Companies are investing in AI tools to improve productivity, automate repetitive tasks, "
        "and deliver better customer experiences. In healthcare, AI systems support early diagnosis, "
        "treatment planning, and patient monitoring. At the same time, governments and researchers are "
        "discussing important ethical questions such as bias, fairness, and privacy. These issues must be "
        "addressed carefully so that AI remains useful and trustworthy for society."
    )
    summarizer = TextSummarizer()
    print(summarizer.summarize(sample_text, ratio=0.35))
