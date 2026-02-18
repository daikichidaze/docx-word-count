from word_counts.tokenizer import tokenize_text


def test_tokenize_spec_cases():
    text = "Hello, hello. don't Don’t member-states state-of-the-art ASEAN’s U.S."

    tokens = tokenize_text(text)

    assert tokens.count("hello") == 2
    assert tokens.count("don't") == 2
    assert tokens.count("member") == 1
    assert tokens.count("states") == 1
    assert tokens.count("state") == 1
    assert tokens.count("of") == 1
    assert tokens.count("the") == 1
    assert tokens.count("art") == 1
    assert tokens.count("asean's") == 1
    assert tokens.count("u") == 1
    assert tokens.count("s") == 1
