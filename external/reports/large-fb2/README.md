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
`doc/reports/beta11-large-fb2-source-review.md`.
