import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core import (check_answer, chunk_sources, content_tokens,  # noqa: E402
                      numbers_in, split_sentences)

SOURCE = [{"title": "Timetable",
           "text": "The ferry leaves every 45 minutes. A return ticket "
                   "costs 18 dollars for adults and 9 dollars for children."}]


class TestTextTools(unittest.TestCase):
    def test_split_sentences_keeps_abbreviations(self):
        parts = split_sentences("Dr. Rahman arrived at 9. The ferry left.")
        self.assertEqual(len(parts), 2)
        self.assertIn("Dr. Rahman", parts[0])

    def test_split_sentences_drops_fragments(self):
        self.assertEqual(split_sentences("Yes. The ferry leaves at nine today."),
                         ["The ferry leaves at nine today."])

    def test_content_tokens_drop_stopwords(self):
        self.assertEqual(content_tokens("The ferry and the harbour"),
                         ["ferry", "harbour"])

    def test_numbers_normalise(self):
        self.assertEqual(numbers_in("paid 1,200 and 33.0% of 18"),
                         ["1200", "33", "18"])

    def test_chunk_sources_adds_pairs(self):
        units = chunk_sources(SOURCE)
        self.assertEqual(len(units), 3)  # two sentences plus one pair


class TestCheckAnswer(unittest.TestCase):
    def test_supported_claim(self):
        result = check_answer("An adult return ticket costs 18 dollars.",
                              SOURCE)
        self.assertEqual(result["claims"][0]["verdict"], "supported")
        self.assertEqual(result["groundedness"], 100.0)

    def test_invented_number_is_flagged(self):
        result = check_answer("An adult return ticket costs 25 dollars.",
                              SOURCE)
        claim = result["claims"][0]
        self.assertEqual(claim["missing_numbers"], ["25"])
        self.assertNotEqual(claim["verdict"], "supported")

    def test_unrelated_claim_is_unsupported(self):
        result = check_answer(
            "The orchestra performed three symphonies last night.", SOURCE)
        self.assertEqual(result["claims"][0]["verdict"], "unsupported")

    def test_partial_claim(self):
        result = check_answer(
            "The ferry leaves every 45 minutes and carries cars to the island.",
            SOURCE)
        self.assertIn(result["claims"][0]["verdict"],
                      ("partial", "supported"))
        self.assertIn("cars", result["claims"][0]["unsupported_words"])

    def test_negation_mismatch_penalised(self):
        plain = check_answer("The ferry leaves every 45 minutes.", SOURCE)
        negated = check_answer("The ferry does not leave every 45 minutes.",
                               SOURCE)
        self.assertLess(negated["claims"][0]["score"],
                        plain["claims"][0]["score"])

    def test_counts_and_groundedness(self):
        result = check_answer(
            "An adult return ticket costs 18 dollars. "
            "The orchestra played all night long yesterday.", SOURCE)
        self.assertEqual(sum(result["counts"].values()), 2)
        self.assertLess(result["groundedness"], 100.0)

    def test_empty_answer_reports_error(self):
        self.assertIn("error", check_answer("", SOURCE))

    def test_missing_sources_report_error(self):
        self.assertIn("error", check_answer(
            "The ferry leaves every 45 minutes today.", []))

    def test_evidence_names_its_document(self):
        result = check_answer("An adult return ticket costs 18 dollars.",
                              SOURCE)
        self.assertEqual(result["claims"][0]["evidence_doc"], "Timetable")


if __name__ == "__main__":
    unittest.main()
