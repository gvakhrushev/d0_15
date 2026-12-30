"""Named file revisions after 1cc7a6992. Never infer them from program output.

Each group is independent. A mixture of old and new files within one group
has no pinned reading, even when all individual hashes are recognized.
"""
GROUPS = {
    "cee2b43a615702093b04778b8369fbd071be4bbb": {
        "04_CERTIFICATES/vp_finite_mincut_holographic_entropy.py":
            "912376ffc614dce16e6cc101e44e3f533f8bf7840a8d1e0bed85f31bdbd49f70",
        "05_EXPERIMENTS/FiniteHolography/finite_mincut_entropy_manifest.json":
            "f00633b136886db155360f40dece7f4bb069032c7b07e0035cdd0b462cc63b72",
        "05_EXPERIMENTS/FiniteHolography/finite_mincut_entropy_summary.json":
            "9ef67562f3feeefd29609ea315355e44903dd1aa62cecb76d563d7981a87f54d",
    },
    "5005984ada2e80ff82f5fed859b7d4c43038b811": {
        "04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py":
            "d9018018d7ccdd175dcaeba25f1bc262ea9ec1f529f3ab0c8d38dd7bfdf57f0c",
        "05_EXPERIMENTS/BlackHoleCapacity/bh_capacity_manifest.json":
            "228bbfed092cda66ed44c9629f64ac8d837cebe557aac024d135e56f9c072544",
        "05_EXPERIMENTS/BlackHoleCapacity/bh_capacity_summary.json":
            "66f59a092984dce6b7658d1af027b7868629bd50e1a14f26568cc579da4a43c3",
        "05_EXPERIMENTS/CriticalCollapseDSS/dss_echo_lattice_summary.json":
            "7d41cf906c09810165aade69f626af9e907a88b690dab87b6cee7f2046b79184",
        "05_EXPERIMENTS/CriticalCollapseDSS/dss_prl2026_manifest.json":
            "e9a33dcf99cc16af0c603f9463e90515c61021cf4ec713353445f574f62cba74",
        "05_EXPERIMENTS/FiniteHodgeComplex/finite_hodge_manifest.json":
            "7b0fadff9031387642031d35e58bbc21a8251c8a22bdb4eff03372fc906234cd",
        "05_EXPERIMENTS/FiniteHodgeComplex/finite_hodge_summary.json":
            "6b0e41ae82c261cbdc92d52f0621e738dfcfbc2c6a06b3eb1ae1fb244120bad1",
        "05_EXPERIMENTS/FiniteHodgeComplex/no_axion_finite_cochain_summary.json":
            "d12e5a4898e5fd258922b72b42bbdf42393fe9a2d608f8ce91d59042bf2e6f52",
        "05_EXPERIMENTS/GravityEH/eh_response_manifest.json":
            "bb8868a3cb1b9f9192fee43f81e686aa91557e94cfa87d6c0b15b1eefc452339",
        "05_EXPERIMENTS/GravityEH/eh_response_summary.json":
            "87a1af99f04f6458b3de2df878ffc42afff10b0ea29e5a73bfacb55de2826a62",
    },
    "52056b13ce4b5720232f2d330b256c9cb14518e6": {
        "04_CERTIFICATES/vp_qnm_delta0_overtone_ladder.py":
            "f8cc22481ef35bdfcfc448a3c77016988ea05f10422fedab67065e1f905f9e12",
        "04_CERTIFICATES/schemas/qnm_delta0_model.schema.json":
            "01dcecec18341846c31bf52a476d89ada72a877186a5b31ca2f55a2373418809",
    },
}

# The two QNM schemas are outside both the program and experiment CSVs.
# Pinned directly from 1cc7a6992. The modes schema has only one revision.
SCHEMAS = {
    "04_CERTIFICATES/schemas/qnm_delta0_model.schema.json":
        "0f3ad8b966ca5bd670708b9e019a468d077a53c49d87acf05120fa8aa1c99612",
    "04_CERTIFICATES/schemas/qnm_extracted_modes.schema.json":
        "3d202ce652be98fdb65f9d1a61f8604d6f2232b717a415b37850c6af8f6138fe",
}


def revision(path, pin, actual):
    if pin is not None and pin == actual:
        return "snapshot"
    for commit, group in GROUPS.items():
        if path in group and group[path] == actual:
            return commit
    return None


def compare(registered, sources, digest):
    """Require a complete revision for each independent change."""
    files, groups, issues = {}, {}, []
    for commit, group in GROUPS.items():
        versions = set()
        for path in group:
            name = path.removeprefix("04_CERTIFICATES/")
            pin = SCHEMAS.get(path)
            if pin is None:
                pin = (sources[path] if path == name else registered[name])["sha256"]
            actual = digest(path)
            version = revision(path, pin, actual)
            versions.add(version)
            if version is None:
                issues.append(f"{path}: missing or changed SHA-256 {actual}")
            files[path] = dict(expected_sha256=pin, actual_sha256=actual, revision=version)
        if None in versions:
            groups[commit] = "unknown"
        elif len(versions) != 1:
            groups[commit] = "mixed"
            issues.append(f"{commit}: mixed passport and certificate revisions")
        else:
            groups[commit] = versions.pop()
    for path, pin in SCHEMAS.items():
        if path in files:
            continue
        actual = digest(path)
        version = revision(path, pin, actual)
        if version is None:
            issues.append(f"{path}: missing or changed SHA-256 {actual}")
        files[path] = dict(expected_sha256=pin, actual_sha256=actual, revision=version)
    return dict(files=files, groups=groups, issues=issues)
