from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from tools.dkb_ollama_semantic_extractor import (
    OllamaClient,
    SemanticExtractionError,
    extract_candidates,
    validate_local_base_url,
    validate_model_payload,
)


SOURCE = "Dacia Jogger. Silnik: Eco-G 120. Moc: 120 KM. Cena: 89 900 zł."
SOURCE_SHA = "a" * 64


class FakeResponse:
    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _limit: int = -1) -> bytes:
        return self.body


class OllamaSemanticExtractorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = {
            "candidates": [
                {
                    "field_label": "Silnik",
                    "value": "Eco-G 120",
                    "source_quote": "Silnik: Eco-G 120.",
                    "candidate_kind": "technical_specification",
                },
                {
                    "field_label": "Cena",
                    "value": "89 900 zł",
                    "source_quote": "Cena: 89 900 zł.",
                    "candidate_kind": "price",
                },
            ],
            "unresolved": [],
        }

    def test_loopback_endpoint_is_required(self) -> None:
        self.assertEqual(validate_local_base_url("http://localhost:11434"), "http://localhost:11434")
        with self.assertRaises(SemanticExtractionError):
            validate_local_base_url("https://example.com")
        with self.assertRaises(SemanticExtractionError):
            validate_local_base_url("http://example.com:11434")
        with self.assertRaises(SemanticExtractionError):
            validate_local_base_url("http://127.0.0.1:8080")

    def test_exact_quotes_and_verbatim_values_are_accepted(self) -> None:
        result = validate_model_payload(
            self.payload,
            source_text=SOURCE,
            source_code="src_test",
            source_sha256=SOURCE_SHA,
            page=9,
            model="qwen2.5:7b-instruct",
        )
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(result["source"]["page"], 9)
        self.assertTrue(result["safety"]["source_quotes_verified_exactly"])
        self.assertFalse(result["safety"]["master_data_mutated"])
        self.assertTrue(all(item["review_status"] == "requires_semantic_review"
                            for item in result["candidates"]))

    def test_model_generated_quote_is_ignored_and_rebuilt_from_source(self) -> None:
        invalid_quote = json.loads(json.dumps(self.payload))
        invalid_quote["candidates"][0]["source_quote"] = "Silnik: Eco-G 130."
        result = validate_model_payload(
            invalid_quote, source_text=SOURCE, source_code="src_test",
            source_sha256=SOURCE_SHA, page=1, model="qwen2.5:7b-instruct",
        )
        self.assertEqual(
            result["candidates"][0]["source_quote"],
            "Dacia Jogger. Silnik: Eco-G 120. Moc: 120 KM. Cena: 89 900 zł.",
        )
        self.assertTrue(result["safety"]["source_quotes_verified_exactly"])

    def test_non_verbatim_value_is_omitted_but_valid_candidates_survive(self) -> None:
        invalid = json.loads(json.dumps(self.payload))
        invalid["candidates"][0]["value"] = "Eco-G 130"
        result = validate_model_payload(
            invalid, source_text=SOURCE, source_code="src_test",
            source_sha256=SOURCE_SHA, page=1, model="qwen2.5:7b-instruct",
        )
        self.assertEqual(result["candidate_count"], 1)
        self.assertEqual(result["candidates"][0]["value"], "89 900 zł")
        self.assertEqual(len(result["unresolved"]), 1)
        self.assertIn("Eco-G 130", result["unresolved"][0])
        self.assertEqual(result["safety"]["invalid_model_candidates_omitted"], 1)

    def test_duplicate_candidate_is_omitted_without_losing_valid_candidates(self) -> None:
        duplicated = json.loads(json.dumps(self.payload))
        duplicated["candidates"].append(dict(duplicated["candidates"][0]))
        result = validate_model_payload(
            duplicated, source_text=SOURCE, source_code="src_test",
            source_sha256=SOURCE_SHA, page=1, model="qwen2.5:7b-instruct",
        )
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(len(result["unresolved"]), 1)
        self.assertIn("duplicate of an earlier candidate", result["unresolved"][0])
        self.assertEqual(result["safety"]["duplicate_candidates_omitted"], 1)
        self.assertEqual(result["safety"]["invalid_model_candidates_omitted"], 0)
        self.assertFalse(result["safety"]["master_data_mutated"])

    def test_unknown_top_level_metadata_is_ignored_and_recorded(self) -> None:
        with_metadata = dict(self.payload, page=5, status="complete")
        result = validate_model_payload(
            with_metadata, source_text=SOURCE, source_code="src_test",
            source_sha256=SOURCE_SHA, page=5, model="qwen2.5:7b-instruct",
        )
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(len(result["unresolved"]), 1)
        self.assertIn("page, status", result["unresolved"][0])
        self.assertTrue(result["safety"]["unknown_top_level_fields_ignored"])
        self.assertFalse(result["safety"]["master_data_mutated"])

    def test_missing_unresolved_list_defaults_to_empty_without_losing_candidates(self) -> None:
        invalid = {"candidates": self.payload["candidates"]}
        result = validate_model_payload(
            invalid, source_text=SOURCE, source_code="src_test",
            source_sha256=SOURCE_SHA, page=1, model="qwen2.5:7b-instruct",
        )
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(result["unresolved"], [])

    def test_missing_candidates_key_is_rejected(self) -> None:
        invalid = {"unresolved": []}
        with self.assertRaisesRegex(SemanticExtractionError, "must contain candidates"):
            validate_model_payload(
                invalid, source_text=SOURCE, source_code="src_test",
                source_sha256=SOURCE_SHA, page=1, model="qwen2.5:7b-instruct",
            )

    def test_client_sends_json_mode_and_zero_temperature(self) -> None:
        response_body = json.dumps({"response": json.dumps(self.payload)}).encode("utf-8")
        client = OllamaClient()
        with patch("urllib.request.urlopen", return_value=FakeResponse(response_body)) as mocked:
            raw = client.generate("test prompt")
        self.assertEqual(json.loads(raw), self.payload)
        request = mocked.call_args.args[0]
        request_body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/generate")
        self.assertEqual(request_body["format"]["type"], "object")
        self.assertEqual(request_body["format"]["required"], ["candidates", "unresolved"])
        self.assertFalse(request_body["format"]["additionalProperties"])
        self.assertFalse(request_body["stream"])
        self.assertEqual(request_body["options"]["temperature"], 0)
        self.assertEqual(request_body["options"]["num_ctx"], 8192)
        self.assertEqual(request_body["options"]["num_predict"], 4096)

    def test_extract_candidates_retries_once_when_model_json_is_malformed(self) -> None:
        responses = ["{", json.dumps(self.payload)]

        class MalformedThenValidClient:
            model = "qwen2.5:7b-instruct"

            def __init__(self):
                self.prompts = []

            def generate(self, prompt: str) -> str:
                self.prompts.append(prompt)
                return responses.pop(0)

        client = MalformedThenValidClient()
        result = extract_candidates(
            SOURCE, source_code="src_test", source_sha256=SOURCE_SHA,
            page=4, client=client,
        )
        self.assertEqual(result["candidate_count"], 2)
        self.assertEqual(len(client.prompts), 2)
        self.assertIn("OUTPUT REPAIR REQUIRED", client.prompts[1])
        self.assertIn("PREVIOUS_RESPONSE", client.prompts[1])

    def test_extract_candidates_fails_closed_after_second_malformed_json(self) -> None:
        class AlwaysMalformedClient:
            model = "qwen2.5:7b-instruct"

            def __init__(self):
                self.calls = 0

            def generate(self, _prompt: str) -> str:
                self.calls += 1
                return "{"

        client = AlwaysMalformedClient()
        with self.assertRaisesRegex(SemanticExtractionError, "after one retry"):
            extract_candidates(
                SOURCE, source_code="src_test", source_sha256=SOURCE_SHA,
                page=4, client=client,
            )
        self.assertEqual(client.calls, 2)

    def test_extract_candidates_binds_source_identity_and_input_hash(self) -> None:
        class StubClient:
            model = "qwen2.5:7b-instruct"

            def __init__(self, payload):
                self.payload = payload

            def generate(self, _prompt: str) -> str:
                return json.dumps(self.payload)

        result = extract_candidates(
            SOURCE, source_code="src_test", source_sha256=SOURCE_SHA,
            page=9, client=StubClient(self.payload),
        )
        self.assertEqual(result["source"]["source_code"], "src_test")
        self.assertEqual(result["source"]["source_sha256"], SOURCE_SHA)
        self.assertEqual(result["source"]["page"], 9)
        self.assertEqual(len(result["input_text_sha256"]), 64)


    def test_extract_candidates_retries_once_when_quote_is_not_exact(self) -> None:
        invalid = json.loads(json.dumps(self.payload))
        invalid["candidates"][0]["value"] = "Eco-G 130"
        responses = [json.dumps(invalid), json.dumps(self.payload)]

        class RepairClient:
            model = "qwen2.5:7b-instruct"

            def __init__(self):
                self.prompts = []

            def generate(self, prompt: str) -> str:
                self.prompts.append(prompt)
                return responses.pop(0)

        client = RepairClient()
        result = extract_candidates(
            SOURCE, source_code="src_test", source_sha256=SOURCE_SHA,
            page=1, client=client,
        )
        self.assertEqual(result["candidate_count"], 1)
        self.assertEqual(len(client.prompts), 1)
        self.assertEqual(result["safety"]["invalid_model_candidates_omitted"], 1)
        self.assertIn("Eco-G 130", result["unresolved"][0])



    def test_extract_candidates_constructs_exact_quote_from_source_value(self) -> None:
        payload = {
            "candidates": [
                {
                    "field_label": "Silnik",
                    "value": "Eco-G 120",
                    "candidate_kind": "technical_specification",
                }
            ],
            "unresolved": [],
        }

        class ValueOnlyClient:
            model = "qwen2.5:7b-instruct"

            def generate(self, prompt: str) -> str:
                self.assert_prompt = prompt
                return json.dumps(payload)

        client = ValueOnlyClient()
        result = extract_candidates(
            SOURCE, source_code="src_test", source_sha256=SOURCE_SHA,
            page=1, client=client,
        )
        candidate = result["candidates"][0]
        self.assertEqual(candidate["value"], "Eco-G 120")
        self.assertEqual(candidate["source_quote"], "Dacia Jogger. Silnik: Eco-G 120. Moc: 120 KM. Cena: 89 900 zł.")
        self.assertIn("do not generate or paraphrase a quotation", client.assert_prompt)
        self.assertTrue(result["safety"]["source_quotes_verified_exactly"])

    def test_non_verbatim_candidate_is_isolated_and_valid_candidates_survive(self) -> None:
        invalid = {
            "candidates": [
                {
                    "field_label": "Silnik",
                    "value": "Eco-G 130",
                    "candidate_kind": "technical_specification",
                },
                {
                    "field_label": "Cena",
                    "value": "89 900 zł",
                    "candidate_kind": "price",
                },
            ],
            "unresolved": [],
        }
        result = validate_model_payload(
            invalid, source_text=SOURCE, source_code="src_test",
            source_sha256=SOURCE_SHA, page=1, model="qwen2.5:7b-instruct",
        )
        self.assertEqual(result["candidate_count"], 1)
        self.assertEqual(result["candidates"][0]["value"], "89 900 zł")
        self.assertEqual(len(result["unresolved"]), 1)
        self.assertIn("Eco-G 130", result["unresolved"][0])
        self.assertEqual(result["safety"]["invalid_model_candidates_omitted"], 1)
        self.assertTrue(result["safety"]["source_quotes_verified_exactly"])

if __name__ == "__main__":
    unittest.main()
