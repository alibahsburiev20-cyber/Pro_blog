from nicheradar.comments import is_pain_point, mine_pain_points


def test_english_pain_points():
    assert is_pain_point("How do I start with this as a beginner?")
    assert is_pain_point("Please make a video about free alternatives")
    assert is_pain_point("Why does nobody talk about budget options?")
    assert is_pain_point("Looking for a good routine, any recommendations?")


def test_russian_pain_points():
    assert is_pain_point("Как найти нормальный гайд по этой теме?")
    assert is_pain_point("Посоветуйте, с чего начать новичку")
    assert is_pain_point("Сделайте видео про бесплатные аналоги")
    assert is_pain_point("Почему никто не снимает про это?")


def test_non_pain_comments_filtered():
    assert not is_pain_point("Great video, thanks!")
    assert not is_pain_point("First!")


def test_mine_dedupes_and_filters_short():
    comments = [
        "How do I do this step 2?",
        "how do i do this step 2?",  # duplicate, different case
        "short",
        "Nice video bro",
        "Please make a video about mobile version",
    ]
    result = mine_pain_points(comments)
    assert len(result) == 2
    assert result[0].startswith("How do I")
