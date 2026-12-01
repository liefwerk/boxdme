from app.mood import classify_film, classify_mood, classify_tone


def test_tone_heavy_from_horror_genre_and_dark_keyword() -> None:
    assert classify_tone(["Horror", "Comedy"], ["dark", "romance"]) == "heavy"


def test_tone_light_from_satire_keywords() -> None:
    assert classify_tone(["Comedy"], ["satire", "spoof"]) == "light"


def test_comedy_horror_dark_not_laughs() -> None:
    mood, _ = classify_film(
        ["Comedy", "Horror", "Romance"],
        ["dark", "romance", "relationship"],
    )
    assert mood != "Laughs"
    assert mood == "Dark & Stormy"


def test_light_comedy_satire_is_laughs() -> None:
    mood, sub = classify_film(["Comedy"], ["satire", "spoof"])
    assert mood == "Laughs"
    assert sub == "Satire"


def test_romance_comedy_with_heartbreak_not_laughs() -> None:
    mood, _ = classify_film(
        ["Romance", "Comedy", "Drama"],
        ["heartbreak", "breakup", "relationship"],
    )
    assert mood != "Laughs"
    assert mood == "Sentimental & ice-cream worthy"


def test_scoring_prefers_stronger_dark_over_comedy_genre() -> None:
    mood, _ = classify_film(
        ["Comedy", "Thriller"],
        ["psychological", "serial killer"],
    )
    assert mood == "Dark & Stormy"


def test_fantasy_genre_alone_is_not_mindbender() -> None:
    mood, sub = classify_film(
        ["Comedy", "Family", "Animation", "Adventure", "Fantasy"],
        ["carousel ", "dog", "wizard", "snail", "absurd"],
    )
    assert mood == "Cozy & Warm"
    assert sub == "Family"  # Family is listed before Animation


def test_mindbender_needs_reality_bending_keyword() -> None:
    assert classify_mood(["Science Fiction", "Drama"], ["alien", "ufo"]) != "Mindbender"
    assert classify_mood(["Comedy", "Science Fiction"], ["time loop"]) == "Mindbender"


def test_family_genre_alone_is_cozy() -> None:
    assert classify_mood(["Family", "Drama"], ["dog", "baseball"]) == "Cozy & Warm"


def test_animation_without_family_needs_cozy_keyword() -> None:
    assert classify_mood(["Animation", "Drama"], ["war", "taliban"]) != "Cozy & Warm"


def test_family_film_with_heavy_subject_is_not_cozy() -> None:
    assert classify_mood(["Family", "Drama"], ["grief", "terminal illness"]) != "Cozy & Warm"


def test_drama_alone_falls_back_to_arthouse() -> None:
    assert classify_mood(["Drama"], ["small town", "father"]) == "Arthouse"


def test_drama_loses_to_a_more_specific_genre() -> None:
    assert classify_mood(["Drama", "War"], ["soldier"]) == "Epic & adventurous"


def test_documentary_is_arthouse() -> None:
    assert classify_mood(["Documentary", "Comedy"], []) == "Arthouse"


def test_ties_go_to_the_first_listed_genre() -> None:
    assert classify_mood(["Crime", "Thriller"], []) == "Underworld & Noir"
    assert classify_mood(["Thriller", "Crime"], []) == "Dark & Stormy"


def test_family_relationship_keywords_are_not_romance() -> None:
    assert classify_mood(["Drama"], ["father daughter relationship", "sibling relationship"]) == "Arthouse"


def test_keywords_match_at_word_start_only() -> None:
    assert classify_mood(["Drama"], ["atheist"]) == "Arthouse"  # not "heist"
    assert classify_mood(["Crime"], ["mobster"]) == "Underworld & Noir"
    _, sub = classify_film(["Comedy"], ["police officer"])
    assert sub != "Workplace"  # not "office"


def test_keyword_sub_mood_beats_genre_sub_mood() -> None:
    assert classify_film(["Horror"], ["slasher"]) == ("Dark & Stormy", "Slasher")
    assert classify_film(["Science Fiction", "Fantasy"], ["time loop"]) == ("Mindbender", "Time travel")


def test_genre_sub_mood_when_no_keyword_matches() -> None:
    assert classify_film(["Horror"], ["cabin"]) == ("Dark & Stormy", "Horror")


def test_dark_comedy_is_laughs_black_humor() -> None:
    assert classify_film(["Comedy", "Drama"], ["dark comedy", "grief"]) == ("Laughs", "Black humor")


def test_dark_comedy_needs_comedy_genre_for_laughs() -> None:
    assert classify_mood(["Drama"], ["black humor", "marriage crisis", "alcoholism"]) != "Laughs"


def test_horror_comedy_stays_dark_and_stormy() -> None:
    assert classify_mood(["Comedy", "Horror"], ["dark comedy", "slasher"]) == "Dark & Stormy"
