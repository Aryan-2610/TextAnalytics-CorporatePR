import re

def count_syllables_in_word(word):
    """
    Manually counts syllables in a single word using linguistic vowel-pattern rules.
    """
    word = word.lower().strip(".,:-_!?()\"'")
    if not word:
        return 0
        
    vowels = "aeiouy"
    count = 0
    
    if word[0] in vowels:
        count += 1
        
    for index in range(1, len(word)):
        if word[index] in vowels and word[index - 1] not in vowels:
            count += 1
            
    if word.endswith("e"):
        count -= 1
        
    if word.endswith("le") and len(word) > 2 and word[-3] not in vowels:
        count += 1 
        
    if count <= 0:
        count = 1
        
    return count

def calculate_linguistic_metrics(text):
    """
    Manually tokenizes text to compute structural analytics, 
    Gunning Fog Index, and Flesch-Kincaid Grade Level formulas from scratch.
    """
    if not text.strip():
        return {"fog_index": 0.0, "flesch_kincaid": 0.0, "total_words": 0, "complex_words": 0}

    sentences = [s for s in re.split(r'[.!?]+', text) if s.strip()]
    total_sentences = max(len(sentences), 1) 
    
    words = [w for w in re.split(r'[^a-zA-Z]+', text) if w.strip()]
    total_words = max(len(words), 1) 
    
    total_syllables = 0
    complex_word_count = 0
    
    for word in words:
        syllables = count_syllables_in_word(word)
        total_syllables += syllables
        
        if syllables >= 3:
            complex_word_count += 1

    avg_sentence_length = total_words / total_sentences
    percent_complex_words = (complex_word_count / total_words) * 100
    avg_syllables_per_word = total_syllables / total_words

    fog = 0.4 * (avg_sentence_length + percent_complex_words)
    fk_grade = (0.39 * avg_sentence_length) + (11.8 * avg_syllables_per_word) - 15.59

    return {
        "total_sentences": total_sentences,
        "total_words": total_words,
        "complex_words": complex_word_count,
        "fog_index": round(max(fog, 0.0), 2),
        "flesch_kincaid": round(max(fk_grade, 0.0), 2),
        "estimated_reading_time_sec": round((total_words / 200) * 60) 
    }