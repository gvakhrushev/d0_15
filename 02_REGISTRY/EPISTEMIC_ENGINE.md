# How to test a D0 result

Find the statement in [claims.csv](claims.csv) or by an old name in
[aliases.csv](aliases.csv). The [claim contract](CLOSURE_CONTRACT.md)
explains the statuses. The [work summary](../00_WORK/STATUS.md) counts
records, while [the GR argument](research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations)
lists the physical premises still needed.

## Four questions

1. **What is fixed?** Identify the preparation, allowed operations, retained
   distinctions and observable. For a limit include the family, maps, norm
   and order of limits.
2. **What was proved?** Read the theorem type or the actual calculation.
   Check which fields were supplied, computed or inferred. Look for a
   counterexample at the same inputs. A different encoding may give the
   same physical observation.
3. **What can change the conclusion?** For an exclusion, name the class
   and the premise that rules out a new construction. For a comparison,
   distinguish a predeclared test from a choice made after seeing the data.
4. **Where is it used?** Give the parent statement and the argument that
   supplies its exact hypothesis. If a transport is missing, state the gap.
   Only a proved application can replace an input.

## Four examples

| Question | Established | What remains |
|---|---|---|
| Does the retained record suffice? | [Unique decoding](../03_FORMALIZATION/D0/Extensions/CompletionAdmissibility.lean) is equivalent to agreement on each realized record. Two admitted executions with identical records and different answers refute it. Any further loss of information preserves the obstruction. | Justify admission, match the preparation and required tests, then compare the actual observable. [The clock example](../04_CERTIFICATES/vp_completion_admissibility.py) needs two choices beyond the product. |
| Does M1 survive translation? | [M1Universality](../03_FORMALIZATION/D0/Foundation/M1Universality.lean#L55-L104) transfers derivability in both directions. For a faithful map, forward uniqueness requires coverage of admitted answers and reverse uniqueness requires a singleton fibre over the chosen answer. For experiments compare readouts. | Check faithfulness, coverage and the protocol duties on the actual systems. The full scope of `D0-M1-UNIVERSALITY-001` remains open. |
| Why restrict the finite scene? | [Book 01](../01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) explains how an addressable extra witness gives a lower bound. Powers of two with exponents 1 or 2 give sizes 2 or 4. | Justify addressability and the bound on kinds of comparison. Allowing exponent 3 also gives size 8. See `D0-GAP-W-WITNESS-PLUS-ONE-001` and `D0-GAP-E-PORT-EXHAUSTION-001`. |
| Does the critical average give the proposed coefficient? | [The unit comparison](../03_FORMALIZATION/D0/Spectral/AlphaLogCesaroMeasurability.lean) gives $1/(3\log\varphi)<1<12288/5$. [The weighted limit](../03_FORMALIZATION/D0/Spectral/PerronPhi3Carrier.lean) specifies the required normalization. | Derive the operator and normalization. The separate exclusion for the quadratic field in `D0-CVFT-F1` uses `ASSUMP-LINDEMANN-LNPHI`. |

## Find the evidence

```sh
python3 -B tools/research_find.py --claim D0-GAP-E-PORT-EXHAUSTION-001
python3 -B tools/research_find.py --claim D0-CVFT-F1
python3 -B tools/gr_assembly.py firewall
```

[Declared assumptions](assumptions.csv) and their [direct references](assumption_review.csv)
are starting points. Inspect the imported statements as well. The
[Lean reference check](LEAN_REFERENCE_AUDIT.md) resolves names. The
[verification procedure](frontier/verification_protocol.md) describes
evidence, controls and integration.

The [earlier account](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/EPISTEMIC_ENGINE.md)
records the historical motivation and campaign statistics.
