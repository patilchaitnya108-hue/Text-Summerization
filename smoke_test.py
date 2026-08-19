from text_summarizer import TextSummarizer

sample = (
    "Artificial intelligence is changing business and healthcare across the world. "
    "Companies are investing in AI tools to improve productivity, automate repetitive tasks, "
    "and deliver better customer experiences. In healthcare, AI systems support early diagnosis, "
    "treatment planning, and patient monitoring. At the same time, governments and researchers are "
    "discussing important ethical questions such as bias, fairness, and privacy. These issues must be "
    "addressed carefully so that AI remains useful and trustworthy for society."
)

print(TextSummarizer().summarize(sample, ratio=0.35))
