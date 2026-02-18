from collections import Counter


def count_words(tokens: list[str]) -> Counter:
    return Counter(tokens)


def sort_word_counts(counts: Counter) -> list[tuple[str, int]]:
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))
