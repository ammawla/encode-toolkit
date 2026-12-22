"""Pydantic models for ENCODE API response objects."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

# the accession of a dataset (experiment, series, annotation, ...): ENCSR, three digits, three letters
DATASET_ACCESSION_RE = re.compile(r"^ENCSR\d{3}[A-Z]{3}$")


def _text(value: object) -> str:
    """A text field as a string. Series and their files carry some of them as lists; join those."""
    if isinstance(value, list):
        return ", ".join(str(v) for v in value if v)
    return "" if value is None else str(value)


def _target_label(target: object) -> str:
    """Label of a target: an embedded object, a path such as /targets/H3K4me3-human/, or a list of either."""
    if isinstance(target, list):
        return ", ".join(label for t in target if (label := _target_label(t)))
    if isinstance(target, dict):
        return target.get("label", "")
    if isinstance(target, str):
        return target.strip("/").split("/")[-1]
    return ""


def _ontology_terms(ontology: object) -> tuple[str, str]:
    """Classification and organ slims of a biosample_ontology object, or of the list a series carries."""
    classifications: list[str] = []
    organs: list[str] = []
    for item in ontology if isinstance(ontology, list) else [ontology]:
        if not isinstance(item, dict):
            continue
        classification = item.get("classification", "")
        if classification and classification not in classifications:
            classifications.append(classification)
        for organ in item.get("organ_slims") or []:
            if organ not in organs:
                organs.append(organ)
    return ", ".join(classifications), ", ".join(organs)


def _extract_assemblies(file_list: list | None) -> list[str]:
    """Extract sorted, deduplicated assembly names from a list of file dicts."""
    if not file_list:
        return []
    return sorted(set(f.get("assembly", "") for f in file_list if isinstance(f, dict) and f.get("assembly")))


def _experiment_assemblies(data: dict, file_list: list) -> list[str]:
    """Assemblies of an experiment: its own ``assembly`` list, else those of its embedded files."""
    own = data.get("assembly")
    if isinstance(own, list) and own:
        return sorted({name for name in own if isinstance(name, str) and name})
    return _extract_assemblies(file_list)


def _experiment_organism(data: dict) -> str:
    """Organism of an experiment. Search results carry it on the replicates' biosamples."""
    organism = data.get("organism")
    if isinstance(organism, dict) and organism.get("scientific_name"):
        return organism["scientific_name"]
    names: list[str] = []
    if isinstance(organism, list):  # a series
        names = [o["scientific_name"] for o in organism if isinstance(o, dict) and o.get("scientific_name")]
    for replicate in data.get("replicates") or []:
        if not isinstance(replicate, dict):
            continue
        biosample = (replicate.get("library") or {}).get("biosample") or {}
        name = (biosample.get("organism") or {}).get("scientific_name", "") if isinstance(biosample, dict) else ""
        if name and name not in names:
            names.append(name)
    return ", ".join(names)


def _extract_audit_counts(data: dict) -> dict[str, int]:
    """Extract all 4 ENCODE audit level counts from an experiment dict.

    Returns a dict with keys: error, not_compliant, warning, internal_action.
    Each level value must be a list; non-list values are treated as 0.
    """
    _zero = {"error": 0, "not_compliant": 0, "warning": 0, "internal_action": 0}
    audit = data.get("audit", {})
    if not isinstance(audit, dict):
        return _zero
    return {
        "error": len(v) if isinstance(v := audit.get("ERROR", []), list) else 0,
        "not_compliant": len(v) if isinstance(v := audit.get("NOT_COMPLIANT", []), list) else 0,
        "warning": len(v) if isinstance(v := audit.get("WARNING", []), list) else 0,
        "internal_action": len(v) if isinstance(v := audit.get("INTERNAL_ACTION", []), list) else 0,
    }


class ExperimentSummary(BaseModel):
    """Condensed experiment info returned from search results."""

    accession: str
    assay_title: str = ""
    target: str = ""
    biosample_summary: str = ""
    organism: str = ""
    organ: str = ""
    biosample_type: str = ""
    status: str = ""
    date_released: str = ""
    description: str = ""
    lab: str = ""
    file_count: int = 0
    replication_type: str = ""
    life_stage: str = ""
    assembly: list[str] = Field(default_factory=list)
    audit_error_count: int = 0
    audit_not_compliant_count: int = 0
    audit_warning_count: int = 0
    audit_internal_action_count: int = 0
    dbxrefs: list[str] = Field(default_factory=list)
    url: str = ""

    @classmethod
    def from_api(cls, data: dict) -> ExperimentSummary:
        """Parse a search hit (the fields EXPERIMENT_SEARCH_FIELDS asks for) or an embedded object."""
        target = _target_label(data.get("target"))

        # Extract lab
        lab = ""
        if data.get("lab"):
            lab_raw = data["lab"]
            if isinstance(lab_raw, str):
                lab = lab_raw.strip("/").split("/")[-1]
            elif isinstance(lab_raw, dict):
                lab = lab_raw.get("title", lab_raw.get("name", ""))

        # Extract biosample type from ontology
        ont = data.get("biosample_ontology")
        biosample_type, organ = (ont, "") if isinstance(ont, str) else _ontology_terms(ont)

        file_list = data.get("files") or []
        assemblies = _experiment_assemblies(data, file_list)
        audit_counts = _extract_audit_counts(data)

        # Extract dbxrefs (GEO accessions, etc.)
        dbxrefs = data.get("dbxrefs") or []

        accession_val = data.get("accession", "")

        return cls(
            accession=accession_val,
            assay_title=_text(data.get("assay_title")),
            target=target,
            biosample_summary=_text(data.get("biosample_summary")),
            organism=_experiment_organism(data),
            organ=organ,
            biosample_type=biosample_type,
            status=data.get("status", ""),
            date_released=data.get("date_released", ""),
            description=_text(data.get("description")),
            lab=lab,
            file_count=len(file_list),
            replication_type=_text(data.get("replication_type")),
            life_stage=_text(data.get("life_stage_age")),
            assembly=assemblies,
            audit_error_count=audit_counts["error"],
            audit_not_compliant_count=audit_counts["not_compliant"],
            audit_warning_count=audit_counts["warning"],
            audit_internal_action_count=audit_counts["internal_action"],
            dbxrefs=dbxrefs,
            url=f"https://www.encodeproject.org/experiments/{accession_val}/" if accession_val else "",
        )


class FileSummary(BaseModel):
    """Condensed file info from search/listing results."""

    accession: str
    file_format: str = ""
    file_type: str = ""
    output_type: str = ""
    output_category: str = ""
    file_size: int = 0
    file_size_human: str = ""
    assembly: str = ""
    biological_replicates: list[int] = Field(default_factory=list)
    technical_replicates: list[str] = Field(default_factory=list)
    status: str = ""
    download_url: str = ""
    s3_uri: str = ""
    md5sum: str = ""
    experiment_accession: str = ""
    experiment_assay: str = ""
    biosample_summary: str = ""
    preferred_default: bool = False
    date_created: str = ""

    @classmethod
    def from_api(cls, data: dict, base_url: str = "https://www.encodeproject.org") -> FileSummary:
        """Parse from ENCODE API file object."""
        href = data.get("href", "")
        download_url = f"{base_url}{href}" if href and not href.startswith("http") else href

        file_size = data.get("file_size", 0) or 0

        # Extract the dataset accession from its path, /<collection>/<accession>/: an experiment,
        # a functional characterization experiment or series, ...
        experiment_accession = ""
        dataset = data.get("dataset", "")
        if isinstance(dataset, str):
            last_segment = dataset.strip("/").split("/")[-1]
            if DATASET_ACCESSION_RE.match(last_segment):
                experiment_accession = last_segment
        elif isinstance(dataset, dict):
            experiment_accession = dataset.get("accession", "")

        return cls(
            accession=data.get("accession", ""),
            file_format=data.get("file_format", ""),
            file_type=data.get("file_type", ""),
            output_type=data.get("output_type", ""),
            output_category=data.get("output_category", ""),
            file_size=file_size,
            file_size_human=_human_size(file_size),
            assembly=data.get("assembly", "") or "",
            biological_replicates=data.get("biological_replicates", []),
            technical_replicates=data.get("technical_replicates", []),
            status=data.get("status", ""),
            download_url=download_url,
            s3_uri=data.get("s3_uri", "") or "",
            md5sum=data.get("md5sum", "") or "",
            experiment_accession=experiment_accession,
            experiment_assay=_text(data.get("assay_title")),
            biosample_summary=_text(data.get("biosample_summary")),
            preferred_default=data.get("preferred_default", False) or False,
            date_created=data.get("date_created", ""),
        )


def _extract_organism(data: dict) -> str:
    """Extract organism from nested ENCODE API data."""
    # Direct organism field (frame=object)
    org = data.get("organism")
    if isinstance(org, dict):
        return org.get("scientific_name", "")
    if isinstance(org, list):  # a series
        return ", ".join(o["scientific_name"] for o in org if isinstance(o, dict) and o.get("scientific_name"))
    if isinstance(org, str) and org:
        return org.strip("/").split("/")[-1]
    # Try replicates path (frame=embedded)
    for rep in data.get("replicates", []):
        if isinstance(rep, dict):
            lib = rep.get("library", {})
            if isinstance(lib, dict):
                bs = lib.get("biosample", {})
                if isinstance(bs, dict):
                    donor = bs.get("donor", {})
                    if isinstance(donor, dict):
                        org2 = donor.get("organism", {})
                        if isinstance(org2, dict):
                            name = org2.get("scientific_name", "")
                            if name:
                                return name
    return ""


class ExperimentDetail(BaseModel):
    """Full experiment details including files list."""

    accession: str
    assay_title: str = ""
    assay_term_name: str = ""
    target: str = ""
    biosample_summary: str = ""
    description: str = ""
    status: str = ""
    date_released: str = ""
    lab: str = ""
    award: str = ""
    organism: str = ""
    organ: str = ""
    biosample_type: str = ""
    life_stage: str = ""
    replication_type: str = ""
    assembly: list[str] = Field(default_factory=list)
    bio_replicate_count: int = 0
    tech_replicate_count: int = 0
    possible_controls: list[str] = Field(default_factory=list)
    related_series: list[str] = Field(default_factory=list)
    documents: list[str] = Field(default_factory=list)
    url: str = ""
    files: list[FileSummary] = Field(default_factory=list)

    # Quality/audit info (all 4 ENCODE levels: ERROR, NOT_COMPLIANT, WARNING, INTERNAL_ACTION)
    audit_error_count: int = 0
    audit_not_compliant_count: int = 0
    audit_warning_count: int = 0
    audit_internal_action_count: int = 0

    @classmethod
    def from_api(cls, data: dict, files: list[dict] | None = None) -> ExperimentDetail:
        """Parse from ENCODE API experiment object (frame=embedded preferred)."""
        target = _target_label(data.get("target"))

        # Extract lab
        lab = ""
        if data.get("lab"):
            lab_raw = data["lab"]
            if isinstance(lab_raw, str):
                lab = lab_raw.strip("/").split("/")[-1]
            elif isinstance(lab_raw, dict):
                lab = lab_raw.get("title", lab_raw.get("name", ""))

        # Extract award/project
        award = ""
        if data.get("award"):
            a = data["award"]
            if isinstance(a, str):
                award = a.strip("/").split("/")[-1]
            elif isinstance(a, dict):
                award = a.get("project", a.get("name", ""))

        # Extract biosample details
        biosample_type, organ = _ontology_terms(data.get("biosample_ontology"))

        # Controls
        controls = []
        for ctrl in data.get("possible_controls", []):
            if isinstance(ctrl, str):
                controls.append(ctrl.strip("/").split("/")[-1])
            elif isinstance(ctrl, dict):
                controls.append(ctrl.get("accession", ""))

        # Use files param if provided, otherwise fall back to data["files"]
        file_dicts = files if files is not None else (data.get("files") or [])
        assemblies = _extract_assemblies(file_dicts)
        audit_counts = _extract_audit_counts(data)

        # Parse files into summaries
        file_summaries = []
        if files:
            file_summaries = [FileSummary.from_api(f) for f in files]

        return cls(
            accession=data.get("accession", ""),
            assay_title=_text(data.get("assay_title")),
            assay_term_name=_text(data.get("assay_term_name")),
            target=target,
            biosample_summary=_text(data.get("biosample_summary")),
            description=_text(data.get("description")),
            status=data.get("status", ""),
            date_released=data.get("date_released", ""),
            lab=lab,
            award=award,
            organism=_extract_organism(data),
            organ=organ,
            biosample_type=biosample_type,
            life_stage=_text(data.get("life_stage_age")),
            replication_type=_text(data.get("replication_type")),
            assembly=assemblies,
            bio_replicate_count=data.get("bio_replicate_count", 0) or 0,
            tech_replicate_count=data.get("tech_replicate_count", 0) or 0,
            possible_controls=controls,
            related_series=[
                s if isinstance(s, str) else s.get("accession", "")
                for s in data.get("related_series", [])
                if isinstance(s, str | dict)
            ],
            documents=[
                d if isinstance(d, str) else d.get("@id", "")
                for d in data.get("documents", [])
                if isinstance(d, str | dict)
            ],
            url=f"https://www.encodeproject.org/experiments/{data.get('accession', '')}/",
            files=file_summaries,
            audit_error_count=audit_counts["error"],
            audit_not_compliant_count=audit_counts["not_compliant"],
            audit_warning_count=audit_counts["warning"],
            audit_internal_action_count=audit_counts["internal_action"],
        )


class DownloadResult(BaseModel):
    """Result of a file download operation."""

    accession: str
    file_path: str = ""
    file_size: int = 0
    file_size_human: str = ""
    success: bool = False
    error: str = ""
    md5_verified: bool = False


def _human_size(size_bytes: int) -> str:
    """Convert bytes to human-readable string."""
    if size_bytes == 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size = float(size_bytes)
    while size >= 1024 and i < len(units) - 1:
        size /= 1024
        i += 1
    return f"{size:.1f} {units[i]}"
