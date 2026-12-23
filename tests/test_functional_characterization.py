"""Functional characterization data: CRISPR screens, MPRA and STARR-seq.

ENCODE stores these as FunctionalCharacterizationExperiment objects under
/functional-characterization-experiments/, and groups them in FunctionalCharacterizationSeries
whose files carry assay_title as a list. The fixtures are live ENCODE responses (2026-09-23),
trimmed to the fields the client reads.
"""

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest

from encode_connector.client.constants import (
    ASSAY_TITLES,
    EXPERIMENT_SEARCH_FIELDS,
    FUNCTIONAL_CHARACTERIZATION_ASSAY_TITLES,
)
from encode_connector.client.encode_client import EncodeClient
from encode_connector.client.models import ExperimentDetail, ExperimentSummary, FileSummary

FIXTURES = Path(__file__).parent / "fixtures"
FCE_PATH = "/functional-characterization-experiments/ENCSR548AQS/"


def _fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def _response(status_code: int, json_data: dict | None = None, headers: dict | None = None) -> httpx.Response:
    return httpx.Response(
        status_code,
        json=json_data,
        headers=headers,
        request=httpx.Request("GET", "https://www.encodeproject.org/"),
    )


def _mock_http(client: EncodeClient, head: AsyncMock) -> AsyncMock:
    """Put a mock httpx client under EncodeClient so a HEAD never leaves the process."""
    http = AsyncMock()
    http.is_closed = False
    http.head = head
    client._client = http
    return http


def _redirect_to(path: str) -> AsyncMock:
    return AsyncMock(return_value=_response(301, headers={"location": f"https://www.encodeproject.org{path}"}))


# ======================================================================
# Search routes functional characterization titles to their object type
# ======================================================================


class TestSearchExperimentsType:
    def test_the_titles(self):
        # the assay_title facet of FunctionalCharacterizationExperiment (live, 2026-12-22); none of
        # these titles has an Experiment
        assert set(FUNCTIONAL_CHARACTERIZATION_ASSAY_TITLES) == {
            "CRISPR screen",
            "proliferation CRISPR screen",
            "Flow-FISH CRISPR screen",
            "FACS CRISPR screen",
            "MPRA",
            "STARR-seq",
            "Control CRISPR screen",
            "Control MPRA",
            "Control STARR-seq",
            "perturbation followed by scRNA-seq",
            "perturbation followed by snATAC-seq",
            "pooled clone sequencing",
        }

    def test_every_title_is_a_known_assay_title(self):
        assert set(FUNCTIONAL_CHARACTERIZATION_ASSAY_TITLES) <= set(ASSAY_TITLES)

    @pytest.mark.parametrize("assay_title", FUNCTIONAL_CHARACTERIZATION_ASSAY_TITLES)
    async def test_a_functional_title_searches_functional_characterization_experiments(self, assay_title):
        client = EncodeClient()
        client._request = AsyncMock(return_value=_fixture("fce_search.json"))

        await client.search_experiments(assay_title=assay_title, organism="Homo sapiens", status="released")

        params = client._request.call_args.args[1]
        assert params["type"] == "FunctionalCharacterizationExperiment"
        assert params["assay_title"] == assay_title
        assert params["field"] == list(EXPERIMENT_SEARCH_FIELDS)

    @pytest.mark.parametrize("assay_title", ["Histone ChIP-seq", "ATAC-seq", None])
    async def test_other_titles_search_experiments(self, assay_title):
        client = EncodeClient()
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        await client.search_experiments(assay_title=assay_title)

        assert client._request.call_args.args[1]["type"] == "Experiment"

    async def test_a_functional_characterization_hit_is_parsed(self):
        client = EncodeClient()
        client._request = AsyncMock(return_value=_fixture("fce_search.json"))

        result = await client.search_experiments(assay_title="proliferation CRISPR screen")

        assert result["total"] == 78
        [exp] = result["results"]
        assert exp.accession == "ENCSR800VEG"
        assert exp.assay_title == "proliferation CRISPR screen"
        assert exp.organism == "Homo sapiens"
        assert exp.biosample_type == "in vitro differentiated cells"
        assert exp.lab == "Yin Shen, UCSF"
        assert exp.file_count == 4
        assert exp.audit_warning_count == 4
        assert exp.audit_internal_action_count == 2

    async def test_a_search_without_hits_is_empty(self):
        """ENCODE answers a search with no hits with 404 and the usual body."""
        client = EncodeClient()
        http = _mock_http(client, head=AsyncMock())
        http.get = AsyncMock(return_value=_response(404, {"@graph": [], "total": 0}))

        result = await client.search_experiments(assay_title="Flow-FISH CRISPR screen", target="GATA1")

        assert result["results"] == []
        assert result["total"] == 0
        assert http.get.call_args.kwargs["params"]["type"] == "FunctionalCharacterizationExperiment"

    async def test_the_organism_walk_reads_the_files_of_functional_characterization_experiments(self, real_head):
        client = EncodeClient()
        head = AsyncMock()
        _mock_http(client, head=head)
        sent = []

        async def mock_request(path, params=None):
            sent.append(dict(params))
            if params["type"] == "File":
                return _fixture("fce_files.json")
            return _fixture("fce_search.json")

        client._request = mock_request

        result = await client.search_files(assay_title="proliferation CRISPR screen", organism="Homo sapiens")

        assert sent[0]["type"] == "FunctionalCharacterizationExperiment"
        assert sent[1]["type"] == "File"
        assert sent[1]["dataset"] == "/functional-characterization-experiments/ENCSR800VEG/"
        # the search hit gave the dataset path, so no HEAD was needed
        head.assert_not_called()
        assert [f.accession for f in result["results"]] == ["ENCFF379RBN", "ENCFF716KBJ"]


# ======================================================================
# get_experiment lists files by the object's own path
# ======================================================================


class TestGetExperiment:
    async def test_files_are_listed_with_the_objects_own_path(self):
        client = EncodeClient()
        sent = []

        async def mock_request(path, params=None):
            sent.append((path, dict(params)))
            if path == "/search/":
                return _fixture("fce_files.json")
            return _fixture("fce_experiment.json")

        client._request = mock_request

        detail = await client.get_experiment("ENCSR548AQS")

        assert sent[1][0] == "/search/"
        assert sent[1][1]["dataset"] == FCE_PATH
        assert detail.assay_title == "MPRA"
        assert detail.organ == "connective tissue, skin of body"
        assert [f.accession for f in detail.files] == ["ENCFF379RBN", "ENCFF716KBJ"]
        assert {f.experiment_accession for f in detail.files} == {"ENCSR548AQS"}
        assert detail.possible_controls == ["ENCSR517VUU"]

    async def test_a_series_is_read(self):
        """/experiments/ENCSR499VAT/ redirects to a FunctionalCharacterizationSeries."""
        client = EncodeClient()
        sent = []

        async def mock_request(path, params=None):
            sent.append(dict(params))
            if path == "/search/":
                return _fixture("fcs_files.json")
            return _fixture("fcs_series.json")

        client._request = mock_request

        detail = await client.get_experiment("ENCSR499VAT")

        assert sent[1]["dataset"] == "/functional-characterization-series/ENCSR499VAT/"
        assert detail.assay_title == "CRISPR screen"
        assert detail.assay_term_name == "CRISPR screen"
        assert detail.organism == "Homo sapiens"
        assert detail.biosample_type == "cell line"
        assert detail.description == ""
        assert [f.experiment_assay for f in detail.files] == ["CRISPR screen", "CRISPR screen"]
        assert [f.experiment_accession for f in detail.files] == ["ENCSR499VAT", "ENCSR499VAT"]

    async def test_the_path_is_remembered_for_list_files(self, real_head):
        client = EncodeClient()
        head = AsyncMock()
        _mock_http(client, head=head)
        sent = []

        async def mock_request(path, params=None):
            sent.append(dict(params))
            if path == "/search/":
                return _fixture("fce_files.json")
            return _fixture("fce_experiment.json")

        client._request = mock_request

        await client.get_experiment("ENCSR548AQS")
        await client.list_files("ENCSR548AQS")

        head.assert_not_called()
        assert sent[-1]["dataset"] == FCE_PATH


# ======================================================================
# list_files resolves the dataset path of an accession
# ======================================================================


class TestListFilesDatasetPath:
    async def test_the_redirect_gives_the_dataset_path(self, real_head):
        client = EncodeClient()
        head = _redirect_to(FCE_PATH)
        _mock_http(client, head=head)
        client._request = AsyncMock(return_value=_fixture("fce_files.json"))

        result = await client.list_files("ENCSR548AQS")

        assert client._request.call_args.args[1]["dataset"] == FCE_PATH
        assert head.call_args.args[0] == "/ENCSR548AQS/"
        assert head.call_args.kwargs["follow_redirects"] is False
        assert result["total"] == 15
        assert [f.experiment_accession for f in result["results"]] == ["ENCSR548AQS", "ENCSR548AQS"]

    async def test_the_path_is_resolved_once_per_accession(self, real_head):
        client = EncodeClient()
        head = _redirect_to(FCE_PATH)
        _mock_http(client, head=head)
        client._request = AsyncMock(return_value=_fixture("fce_files.json"))

        await client.list_files("ENCSR548AQS")
        await client.list_files("ENCSR548AQS", file_format="fastq")

        assert head.call_count == 1
        assert client._request.call_args.args[1]["dataset"] == FCE_PATH

    async def test_an_experiment_keeps_its_path(self, real_head):
        client = EncodeClient()
        _mock_http(client, head=_redirect_to("/experiments/ENCSR133RZO/"))
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        await client.list_files("ENCSR133RZO")

        assert client._request.call_args.args[1]["dataset"] == "/experiments/ENCSR133RZO/"

    @pytest.mark.parametrize(
        "head",
        [
            # unreleased data without credentials: the dataset may exist
            AsyncMock(return_value=_response(403)),
            AsyncMock(return_value=_response(301)),  # no Location header
            AsyncMock(return_value=_response(301, headers={"location": "https://www.encodeproject.org/"})),
        ],
        ids=["forbidden", "no-location", "unrelated-location"],
    )
    async def test_a_failed_head_falls_back_to_the_experiment_path(self, real_head, head):
        client = EncodeClient()
        _mock_http(client, head=head)
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        result = await client.list_files("ENCSR548AQS")

        assert client._request.call_args.args[1]["dataset"] == "/experiments/ENCSR548AQS/"
        assert result == {"results": [], "total": 0}

    async def test_an_accession_that_does_not_exist_is_an_error(self, real_head):
        # a typo used to answer like an experiment without matching files: {"files": [], "total": 0}
        client = EncodeClient()
        _mock_http(client, head=AsyncMock(return_value=_response(404)))
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        with pytest.raises(ValueError, match="No ENCODE dataset with accession ENCSR000XXX"):
            await client.list_files("ENCSR000XXX")

        client._request.assert_not_called()

    @pytest.mark.parametrize(
        "first",
        [httpx.ConnectTimeout("timed out"), _response(503)],
        ids=["connect-timeout", "unavailable"],
    )
    async def test_a_transient_head_failure_is_retried(self, real_head, first):
        client = EncodeClient()
        head = AsyncMock(side_effect=[first, _redirect_to(FCE_PATH).return_value])
        _mock_http(client, head=head)
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        with patch("encode_connector.client.encode_client.asyncio.sleep", new=AsyncMock()):
            await client.list_files("ENCSR548AQS")

        assert head.call_count == 2
        assert client._request.call_args.args[1]["dataset"] == FCE_PATH

    @pytest.mark.parametrize(
        "head",
        [
            AsyncMock(side_effect=httpx.ConnectTimeout("timed out")),
            AsyncMock(return_value=_response(503)),
            AsyncMock(return_value=_response(429)),
            AsyncMock(return_value=_response(500)),
        ],
        ids=["connect-timeout", "unavailable", "rate-limited", "server-error"],
    )
    async def test_a_head_that_keeps_failing_is_an_error_not_an_empty_listing(self, real_head, head):
        # the experiment path would match no file of a CRISPR screen, MPRA or STARR-seq
        client = EncodeClient()
        _mock_http(client, head=head)
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        with (
            patch("encode_connector.client.encode_client.asyncio.sleep", new=AsyncMock()),
            pytest.raises(httpx.HTTPError),
        ):
            await client.list_files("ENCSR548AQS")

        client._request.assert_not_called()

    async def test_a_failed_head_is_tried_again_on_the_next_call(self, real_head):
        client = EncodeClient()
        head = AsyncMock(side_effect=[*[httpx.ConnectError("offline")] * 4, _redirect_to(FCE_PATH).return_value])
        _mock_http(client, head=head)
        client._request = AsyncMock(return_value={"@graph": [], "total": 0})

        with patch("encode_connector.client.encode_client.asyncio.sleep", new=AsyncMock()):
            with pytest.raises(httpx.ConnectError):
                await client.list_files("ENCSR548AQS")
            await client.list_files("ENCSR548AQS")

        assert head.call_count == 5
        assert client._request.call_args.args[1]["dataset"] == FCE_PATH


# ======================================================================
# Fields ENCODE sends as a list
# ======================================================================


class TestListValuedFields:
    def test_a_series_file_parses(self):
        """Files of a FunctionalCharacterizationSeries carry assay_title as a list."""
        raw = _fixture("fcs_files.json")["@graph"][0]
        assert raw["assay_title"] == ["CRISPR screen"]

        summary = FileSummary.from_api(raw)

        assert summary.accession == "ENCFF523VJB"
        assert summary.experiment_assay == "CRISPR screen"
        assert summary.biosample_summary == ""

    def test_several_values_are_joined(self):
        raw = {**_fixture("fcs_files.json")["@graph"][0], "assay_title": ["CRISPR screen", "MPRA"]}

        assert FileSummary.from_api(raw).experiment_assay == "CRISPR screen, MPRA"

    def test_a_series_as_experiment_summary(self):
        summary = ExperimentSummary.from_api(_fixture("fcs_series.json"))

        assert summary.assay_title == "CRISPR screen"
        assert summary.biosample_type == "cell line"
        assert summary.organism == "Homo sapiens"

    def test_a_list_of_targets_is_joined(self):
        data = {
            "accession": "ENCSR867OGI",
            "target": ["/targets/H3K4me3-human/", {"label": "CTCF"}],
        }

        assert ExperimentSummary.from_api(data).target == "H3K4me3-human, CTCF"
        assert ExperimentDetail.from_api(data).target == "H3K4me3-human, CTCF"

    async def test_a_file_search_page_with_a_series_file(self):
        client = EncodeClient()
        client._request = AsyncMock(return_value=_fixture("fcs_files.json"))

        result = await client.search_files(assay_title="CRISPR screen")

        assert [f.experiment_assay for f in result["results"]] == ["CRISPR screen", "CRISPR screen"]

    async def test_the_search_files_tool_answers(self):
        from encode_connector.server.main import encode_search_files

        client = EncodeClient()
        client._request = AsyncMock(return_value=_fixture("fcs_files.json"))
        with patch("encode_connector.server.main._get_client", new=AsyncMock(return_value=client)):
            reply = json.loads(await encode_search_files(assay_title="CRISPR screen"))

        assert reply["total"] == 2
        assert reply["results"][0]["experiment_assay"] == "CRISPR screen"
