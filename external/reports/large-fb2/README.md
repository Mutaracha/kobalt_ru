# Large FB2 — source-path investigation

Input: original split ZIP in `external/examples/large FB2/`, unchanged.
Runtime under investigation: source53cd563b / build100079; canonical beta11
series at9cf5990, upstream9f74370f. This evidence does not include an execution
of that runtime opening the original book or a device memory measurement.

`source-probe.json` is a host result from `probe.py`: complete ZIP/CRC and XML
read, SHA-256, original part hashes, and comparisons to verified predicates in
the fully patched export. The mode field explicitly distinguishes static source
path analysis from native execution. The tool stops if those source predicates
change; it is not a general C++ interpreter and should be retired/revised after
implementing large-file support.

Reproduce after exporting the current complete beta11 series:

```sh
python3 external/reports/large-fb2/probe.py \
  --source build/source-beta11 \
  --parts 'external/examples/large FB2'
python3 -m unittest discover -s external/reports/large-fb2 -p 'test_*.py' -v
```

The temporary combined ZIP is closed/deleted automatically, no extraction or
book modification occurs. DTD/entity declarations are refused by this host
probe; this is not a change to Kobalt format policy. Five synthetic tests cover
this evidence tool, not the native reader.

Findings and the minimal next implementation boundary:
`doc/archive/beta11/beta11-large-fb2-source-review.md`.

## Binary separation experiment

`separate_binary.py` is a host-only experiment, not an app dependency/importer.
It builds a byte-range index and a small XML projection from a **scratch copy**
of the reconstructed raw UTF-8 FB2, keeping binary element shells/IDs and all
other bytes. Resources decode on demand from the unchanged original.

```sh
python3 external/reports/large-fb2/separate_binary.py \
  --book build/large-review/original.fb2 \
  --work build/large-review/separated-new --verify-all
```

The work directory must not exist. Never install the projected XML as a book:
without a native binary resolver its empty shells cannot supply images.
`binary-separation.json` records the all188-resources verification against an
independent per-resource baseline, without retaining decoded images. Both tools
plus separation tests total18 passing host tests; this is not layout validation.
See `doc/archive/beta11/beta11-fb2-binary-separation.md` for the remaining integration.
