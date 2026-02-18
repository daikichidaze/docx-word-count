from word_counts.counter import count_words, sort_word_counts


def test_count_and_sort_by_count_desc_then_word_asc():
    tokens = ["banana", "apple", "banana", "apple", "carrot"]

    counts = count_words(tokens)
    sorted_items = sort_word_counts(counts)

    assert sorted_items == [("apple", 2), ("banana", 2), ("carrot", 1)]
