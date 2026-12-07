from src.textnorm import normalise, clean_document

def test_curly_quotes_and_dashes():
    assert normalise("It’s “horribly written” — really") == "It's \"horribly written\" - really"

def test_whitespace_and_invisible():
    assert normalise("a  b​\n\tc") == "a b c"

def test_clean_document_keeps_paragraphs():
    assert clean_document("p1  line\r\n\r\n\r\n\r\np2") == "p1 line\n\np2\n"
