# Python ↔ Rust Converter — External Technical Handoff

**External technical snapshot:** 2026-08-04  
**Package:** `0.1.0.dev13`  
**Dictionary:** `0.6.0`  
**Product status:** `FOUNDATION_ONLY`  
**Release:** `BLOCKED`

## Chapter purpose

This is the complete external orientation document. It is designed to let a reviewer establish the project’s real claim, current numerical state, evidence posture, and next decision without treating the converter as more complete than it is.

## Non-negotiable claim boundary

The converter currently supports exact experimental typed single-function slices. It does not support arbitrary Python, arbitrary Rust, arbitrary projects, dependencies, ownership/lifetime inference, effects, I/O, async, concurrency, unsafe code, machine-code equivalence, or release-ready conversion.

`FIXTURE_EVIDENCED` means retained evidence for an exact bounded form. It does not mean a language construct is generally verified. There are zero trusted rules and zero generally verified constructs.

## Current factual anchors

- Package `0.1.0.dev13` and dictionary `0.6.0` are the current snapshot.
- The canonical dictionary has 115 executable rules: 59 Python→Rust and 56 Rust→Python.
- All 115 rules are `FIXTURE_EVIDENCED`; zero rules are `TRUSTED`.
- Both generally verified construct lists are intentionally empty.
- The runtime is designed to be deterministic, local, dependency-free, and free of runtime AI or network calls.
- Unsupported syntax, types, semantics, stale evidence, and missing toolchains must stop or be recorded explicitly.
- The converter currently targets one typed top-level pure function, not an arbitrary project.
- The shared value domain covers exact `int`/`i64`, `bool`, `list[int]`/`&[i64]`, and `list[bool]`/`&[bool]` forms.
- The current cross-language integer domain is signed `i64`; Python arbitrary-precision behavior outside that boundary is not supported.
- Known named boundaries include integer overflow, division by zero, checked-index out-of-range, and unsupported source forms.
- Pass 12 is historical composition evidence over the former 75-rule set; it added no new rule IDs.
- Pass 13 promoted 40 individually evidenced rules after a 1,098-check independent artifact audit.
- Pass 13 held-out composition accepted 40 fresh programs, recorded two nearby unsupported probes, and passed a 688-check audit.
- The current formal decision is `PATH_HAS_EVIDENCED_NEXT_BATCH_SIGNAL`, not a general conversion claim.
- Machine-code work is blocked until 500 genuinely distinct evidenced rules exist with substantial support in both directions.
- Release remains blocked.

## Chapter-specific analysis

- The intended customer action is source input in one language and verified generated source in the other language, within a declared profile.
- The product premise is deterministic rule application, not runtime text generation or an online service.
- The project’s most important safety feature is its ability to say unsupported instead of producing a plausible-looking guess.
- A rule is counted once by semantic purpose; repeated tests add confidence but do not inflate the milestone.
- The evidence hierarchy separates exact fixture support, held-out composition evidence, broader trust, and release readiness.
- The held-out pass supports continued experimentation, while the zero trusted-rule count prevents premature marketing claims.
- The detailed ledger below is repeated throughout this handoff from different review perspectives so each chapter can be read independently.

## Current evidence and gate summary

| Item | Current recorded value |
| --- | --- |
| Individual-rule evidence | 115 `FIXTURE_EVIDENCED` rules; zero `TRUSTED` rules. |
| Pass 13 individual audit | PASS; 1,098 checks across 40 newly promoted candidate fixtures. |
| Pass 13 held-out evaluation | PASS; 40 accepted, zero failed, two explicit unsupported probes. |
| Pass 13 held-out audit | PASS; 688 checks. |
| Next prepared campaign | 1000 pairs, 2000 directional experiments, status `PREPARED_NOT_STARTED`. |
| Unique-rule milestone | 115 of 500. |
| Machine-code gate | `BLOCKED`. |
| Release decision | `BLOCKED`. |

A pass at one row does not erase the gate in a later row. The evidence boundaries are deliberately cumulative and separate.

## Rule-family matrix

This matrix is derived from the canonical rule records. A family count is an inventory aid, not a claim that the language feature is generally supported.

- `python_to_rust` / `assignment`: **4** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_assignment_initialize_bool_to_rs_v1`, `py_assignment_initialize_int_to_rs_v1`, `py_assignment_reassign_bool_to_rs_v1`, `py_assignment_reassign_int_to_rs_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `augmented_assignment`: **3** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_augassign_add_checked_i64_v1`, `py_augassign_mul_checked_i64_v1`, `py_augassign_sub_checked_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `binary_operation`: **5** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_floor_div_checked_i64_v1`, `py_int_add_checked_i64_v1`, `py_int_mul_checked_i64_v1`, `py_int_sub_checked_i64_v1`, `py_mod_checked_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `chained_comparison`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_i64_chain_le_le_to_rs_bool_v1`, `py_i64_chain_lt_lt_to_rs_bool_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `checked_list_index`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_list_bool_index_checked_to_rs_slice_bool_v1`, `py_list_int_index_checked_to_rs_slice_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `comparison`: **18** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_bool_compare_eq_to_rs_bool_v1`, `py_bool_compare_gt_to_rs_bool_v1`, `py_bool_compare_gte_to_rs_bool_v1`, `py_bool_compare_lt_to_rs_bool_v1`, `py_bool_compare_lte_to_rs_bool_v1`, `py_bool_compare_ne_to_rs_bool_v1`, `py_int_compare_eq_to_rs_i64_v1`, `py_int_compare_ge_to_rs_i64_v1`, `py_int_compare_gt_to_rs_i64_v1`, `py_int_compare_le_to_rs_i64_v1`, `py_int_compare_lt_to_rs_i64_v1`, `py_int_compare_ne_to_rs_i64_v1`, `py_list_bool_compare_eq_to_rs_slice_bool_v1`, `py_list_bool_compare_lt_to_rs_slice_bool_v1`, `py_list_bool_compare_ne_to_rs_slice_bool_v1`, `py_list_int_compare_eq_to_rs_slice_i64_v1`, `py_list_int_compare_lt_to_rs_slice_i64_v1`, `py_list_int_compare_ne_to_rs_slice_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `for_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_for_list_bool_to_rs_iter_v1`, `py_for_list_int_to_rs_iter_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `if_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_if_with_else_to_rs_v1`, `py_if_without_else_to_rs_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `literal`: **5** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_bool_literal_false_to_rs_bool_v1`, `py_bool_literal_true_to_rs_bool_v1`, `py_int_literal_negative_to_rs_i64_v1`, `py_int_literal_positive_to_rs_i64_v1`, `py_int_literal_zero_to_rs_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `logical_operation`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_bool_and_to_rs_bool_v1`, `py_bool_or_to_rs_bool_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `membership`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_bool_in_list_bool_to_rs_slice_contains_v1`, `py_int_in_list_int_to_rs_slice_contains_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `parameter`: **4** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_parameter_bool_to_rs_v1`, `py_parameter_int_to_rs_v1`, `py_parameter_list_bool_to_rs_v1`, `py_parameter_list_int_to_rs_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `range_for_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_for_range_start_stop_i64_to_rs_range_v1`, `py_for_range_stop_i64_to_rs_range_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `return_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_return_statement_bool_to_rs_v1`, `py_return_statement_int_to_rs_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `return_type`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_return_type_bool_to_rs_v1`, `py_return_type_int_to_rs_v1`. Each ID covers only its exact recorded form and preconditions.

- `python_to_rust` / `unary_operation`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `py_bool_not_to_rs_bool_v1`, `py_unary_neg_checked_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `assignment`: **4** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_assignment_initialize_bool_to_py_v1`, `rs_assignment_initialize_i64_to_py_v1`, `rs_assignment_reassign_bool_to_py_v1`, `rs_assignment_reassign_i64_to_py_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `chained_comparison`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_i64_chain_le_le_to_py_bool_v1`, `rs_i64_chain_lt_lt_to_py_bool_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `checked_i64_helper`: **6** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_checked_add_i64_to_py_i64_v1`, `rs_checked_mul_i64_to_py_i64_v1`, `rs_checked_neg_i64_to_py_i64_v1`, `rs_checked_sub_i64_to_py_i64_v1`, `rs_py_floor_div_i64_to_py_i64_v1`, `rs_py_mod_i64_to_py_i64_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `checked_list_index`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_slice_bool_index_checked_to_py_list_bool_v1`, `rs_slice_i64_index_checked_to_py_list_int_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `comparison`: **18** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_bool_compare_eq_to_py_bool_v1`, `rs_bool_compare_gt_to_py_bool_v1`, `rs_bool_compare_gte_to_py_bool_v1`, `rs_bool_compare_lt_to_py_bool_v1`, `rs_bool_compare_lte_to_py_bool_v1`, `rs_bool_compare_ne_to_py_bool_v1`, `rs_i64_compare_eq_to_py_int_v1`, `rs_i64_compare_ge_to_py_int_v1`, `rs_i64_compare_gt_to_py_int_v1`, `rs_i64_compare_le_to_py_int_v1`, `rs_i64_compare_lt_to_py_int_v1`, `rs_i64_compare_ne_to_py_int_v1`, `rs_slice_bool_compare_eq_to_py_list_bool_v1`, `rs_slice_bool_compare_lt_to_py_list_bool_v1`, `rs_slice_bool_compare_ne_to_py_list_bool_v1`, `rs_slice_i64_compare_eq_to_py_list_int_v1`, `rs_slice_i64_compare_lt_to_py_list_int_v1`, `rs_slice_i64_compare_ne_to_py_list_int_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `for_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_for_slice_bool_to_py_iter_v1`, `rs_for_slice_i64_to_py_iter_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `if_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_if_with_else_to_py_v1`, `rs_if_without_else_to_py_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `literal`: **5** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_bool_literal_false_to_py_bool_v1`, `rs_bool_literal_true_to_py_bool_v1`, `rs_i64_literal_negative_to_py_int_v1`, `rs_i64_literal_positive_to_py_int_v1`, `rs_i64_literal_zero_to_py_int_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `logical_operation`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_bool_and_to_py_bool_v1`, `rs_bool_or_to_py_bool_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `membership`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_slice_contains_bool_to_py_bool_in_list_v1`, `rs_slice_contains_i64_to_py_int_in_list_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `parameter`: **4** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_parameter_bool_to_py_v1`, `rs_parameter_i64_to_py_v1`, `rs_parameter_slice_bool_to_py_v1`, `rs_parameter_slice_i64_to_py_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `range_for_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_for_range_start_stop_i64_to_py_range_v1`, `rs_for_range_stop_i64_to_py_range_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `return_statement`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_return_statement_bool_to_py_v1`, `rs_return_statement_i64_to_py_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `return_type`: **2** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_return_type_bool_to_py_v1`, `rs_return_type_i64_to_py_v1`. Each ID covers only its exact recorded form and preconditions.

- `rust_to_python` / `unary_operation`: **1** rule(s); statuses `FIXTURE_EVIDENCED`; IDs `rs_bool_not_to_py_bool_v1`. Each ID covers only its exact recorded form and preconditions.

## Complete canonical rule ledger

Every entry below comes from a canonical executable dictionary file. The same corpus is presented in each chapter with a different review question so the handoff can be read as independent technical references.

### 001. `py_assignment_initialize_bool_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: assignment, phase: initialize, value_type: bool` → `kind: assignment, phase: initialize, value_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_assignment_initialize_bool_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 002. `py_assignment_initialize_int_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: assignment, phase: initialize, value_type: int` → `kind: assignment, phase: initialize, value_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_assignment_initialize_int_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 003. `py_assignment_reassign_bool_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: assignment, phase: reassign, value_type: bool` → `kind: assignment, phase: reassign, value_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_assignment_reassign_bool_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 004. `py_assignment_reassign_int_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: assignment, phase: reassign, value_type: int` → `kind: assignment, phase: reassign, value_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_assignment_reassign_int_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 005. `py_augassign_add_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: augmented_assignment, operator: +, operand_type: int` → `kind: checked_i64_assignment, operator: +, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_augassign_add_checked_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `+`.

### 006. `py_augassign_mul_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: augmented_assignment, operator: *, operand_type: int` → `kind: checked_i64_assignment, operator: *, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_augassign_mul_checked_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `*`.

### 007. `py_augassign_sub_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: augmented_assignment, operator: -, operand_type: int` → `kind: checked_i64_assignment, operator: -, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_augassign_sub_checked_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `-`.

### 008. `py_bool_and_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: logical_operation, operand_type: bool, operator: and` → `kind: logical_operation, operand_type: bool, operator: &&` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool expressions without effects. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_01_bool_and/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_01_bool_and/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_01_bool_and/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_01_bool_and/parity.json; reports/pass_13_rule_evidence/py_bool_and_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `and`.

### 009. `py_bool_compare_eq_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: ==, operand_type: bool` → `kind: comparison, operator: ==, operand_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_bool_compare_eq_to_rs_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 010. `py_bool_compare_gt_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: bool, operator: >` → `kind: comparison, operand_type: bool, operator: >` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_05_bool_gt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_05_bool_gt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_05_bool_gt/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_05_bool_gt/parity.json; reports/pass_13_rule_evidence/py_bool_compare_gt_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>`.

### 011. `py_bool_compare_gte_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: bool, operator: >=` → `kind: comparison, operand_type: bool, operator: >=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_06_bool_gte/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_06_bool_gte/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_06_bool_gte/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_06_bool_gte/parity.json; reports/pass_13_rule_evidence/py_bool_compare_gte_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>=`.

### 012. `py_bool_compare_lt_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: bool, operator: <` → `kind: comparison, operand_type: bool, operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_03_bool_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_03_bool_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_03_bool_lt/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_03_bool_lt/parity.json; reports/pass_13_rule_evidence/py_bool_compare_lt_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 013. `py_bool_compare_lte_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: bool, operator: <=` → `kind: comparison, operand_type: bool, operator: <=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_04_bool_lte/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_04_bool_lte/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_04_bool_lte/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_04_bool_lte/parity.json; reports/pass_13_rule_evidence/py_bool_compare_lte_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<=`.

### 014. `py_bool_compare_ne_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: !=, operand_type: bool` → `kind: comparison, operator: !=, operand_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_bool_compare_ne_to_rs_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 015. `py_bool_in_list_bool_to_rs_slice_contains_v1`
- **Direction, mapping, and status:** `python_to_rust` — `element_type: bool, kind: membership` → `element_type: bool, kind: slice_contains` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: element is exact bool; collection is exact list[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_15_bool_membership/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_15_bool_membership/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_15_bool_membership/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_15_bool_membership/parity.json; reports/pass_13_rule_evidence/py_bool_in_list_bool_to_rs_slice_contains_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 016. `py_bool_literal_false_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: literal, type: bool, category: false` → `kind: literal, type: bool, category: false` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_bool_literal_false_to_rs_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 017. `py_bool_literal_true_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: literal, type: bool, category: true` → `kind: literal, type: bool, category: true` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_bool_literal_true_to_rs_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 018. `py_bool_not_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: unary_operation, operator: not, operand_type: bool` → `kind: unary_operation, operator: !, operand_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_bool_not_to_rs_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `not`.

### 019. `py_bool_or_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: logical_operation, operand_type: bool, operator: or` → `kind: logical_operation, operand_type: bool, operator: ||` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool expressions without effects. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_02_bool_or/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_02_bool_or/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_02_bool_or/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_02_bool_or/parity.json; reports/pass_13_rule_evidence/py_bool_or_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `or`.

### 020. `py_floor_div_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: binary_operation, operator: //, operand_type: int` → `kind: checked_i64_helper, helper: py_floor_div_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: all operands are exact Python int values, not bool; all inputs and successful results remain within signed i64. Preconditions: evaluation order is left-to-right; overflow is a declared fail-closed INTEGER_OVERFLOW boundary. Unsupported boundary: divisor is zero; i64::MIN divided by -1; non-int operand; implicit bool-as-int coercion.
- **Evidence references:** reports/PASS_07A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_07a_host_evidence_audit.json; .converter-work/pass07_hostverify_p2r_003/rust_candidate/conversion_map.json; .converter-work/pass07_hostverify_p2r_003/evidence/parity.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `//`. Its target helper is `py_floor_div_i64`.

### 021. `py_for_list_bool_to_rs_iter_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: for_statement, iterable_type: list[bool]` → `kind: for_statement, iterable_type: &[bool]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_for_list_bool_to_rs_iter_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 022. `py_for_list_int_to_rs_iter_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: for_statement, iterable_type: list[int]` → `kind: for_statement, iterable_type: &[i64]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_for_list_int_to_rs_iter_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 023. `py_for_range_start_stop_i64_to_rs_range_v1`
- **Direction, mapping, and status:** `python_to_rust` — `form: start_stop, kind: range_for_statement` → `form: start_stop, kind: range_for_statement` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: range endpoints are exact signed i64; implicit positive step only. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_20_range_start_stop/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_20_range_start_stop/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_20_range_start_stop/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_20_range_start_stop/parity.json; reports/pass_13_rule_evidence/py_for_range_start_stop_i64_to_rs_range_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 024. `py_for_range_stop_i64_to_rs_range_v1`
- **Direction, mapping, and status:** `python_to_rust` — `form: stop, kind: range_for_statement` → `form: stop, kind: range_for_statement` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: range endpoints are exact signed i64; implicit positive step only. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_19_range_stop/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_19_range_stop/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_19_range_stop/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_19_range_stop/parity.json; reports/pass_13_rule_evidence/py_for_range_stop_i64_to_rs_range_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 025. `py_i64_chain_le_le_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: chained_comparison, operand_type: int, operator: <=` → `kind: logical_pair_of_comparisons, operand_type: i64, operator: <=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: three effect-free exact int names or literals only. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_18_chain_lte/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_18_chain_lte/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_18_chain_lte/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_18_chain_lte/parity.json; reports/pass_13_rule_evidence/py_i64_chain_le_le_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<=`.

### 026. `py_i64_chain_lt_lt_to_rs_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: chained_comparison, operand_type: int, operator: <` → `kind: logical_pair_of_comparisons, operand_type: i64, operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: three effect-free exact int names or literals only. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_17_chain_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_17_chain_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_17_chain_lt/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_17_chain_lt/parity.json; reports/pass_13_rule_evidence/py_i64_chain_lt_lt_to_rs_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 027. `py_if_with_else_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: if_statement, has_else: True` → `kind: if_statement, has_else: True` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_if_with_else_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 028. `py_if_without_else_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: if_statement, has_else: False` → `kind: if_statement, has_else: False` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_if_without_else_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 029. `py_int_add_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: binary_operation, operator: +, operand_type: int` → `kind: checked_i64_helper, helper: checked_add_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: all operands are exact Python int values, not bool; all inputs and successful results remain within signed i64. Preconditions: evaluation order is left-to-right; overflow is a declared fail-closed INTEGER_OVERFLOW boundary. Unsupported boundary: arbitrary-precision result or intermediate outside signed i64; non-int operand; implicit bool-as-int coercion.
- **Evidence references:** reports/pass_05_external_rust_host_run.txt; reports/project_gate_latest.json; tests/fixtures/python_to_rust/005_count_true/program.py; reports/pass_09a_host_evidence_audit.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `+`. Its target helper is `checked_add_i64`.

### 030. `py_int_compare_eq_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: ==, operand_type: int` → `kind: comparison, operator: ==, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_compare_eq_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 031. `py_int_compare_ge_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: >=, operand_type: int` → `kind: comparison, operator: >=, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_compare_ge_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>=`.

### 032. `py_int_compare_gt_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: >, operand_type: int` → `kind: comparison, operator: >, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_compare_gt_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>`.

### 033. `py_int_compare_le_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: <=, operand_type: int` → `kind: comparison, operator: <=, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_compare_le_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<=`.

### 034. `py_int_compare_lt_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: <, operand_type: int` → `kind: comparison, operator: <, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_compare_lt_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 035. `py_int_compare_ne_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operator: !=, operand_type: int` → `kind: comparison, operator: !=, operand_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_compare_ne_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 036. `py_int_in_list_int_to_rs_slice_contains_v1`
- **Direction, mapping, and status:** `python_to_rust` — `element_type: int, kind: membership` → `element_type: i64, kind: slice_contains` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: element is exact int; collection is exact list[int]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_10_int_membership/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_10_int_membership/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_10_int_membership/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_10_int_membership/parity.json; reports/pass_13_rule_evidence/py_int_in_list_int_to_rs_slice_contains_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 037. `py_int_literal_negative_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: literal, type: int, category: negative` → `kind: literal, type: i64, category: negative` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_literal_negative_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 038. `py_int_literal_positive_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: literal, type: int, category: positive` → `kind: literal, type: i64, category: positive` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_literal_positive_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 039. `py_int_literal_zero_to_rs_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: literal, type: int, category: zero` → `kind: literal, type: i64, category: zero` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_int_literal_zero_to_rs_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 040. `py_int_mul_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: binary_operation, operator: *, operand_type: int` → `kind: checked_i64_helper, helper: checked_mul_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: all operands are exact Python int values, not bool; all inputs and successful results remain within signed i64. Preconditions: evaluation order is left-to-right; overflow is a declared fail-closed INTEGER_OVERFLOW boundary. Unsupported boundary: arbitrary-precision result or intermediate outside signed i64; non-int operand; implicit bool-as-int coercion.
- **Evidence references:** reports/pass_05_external_rust_host_run.txt; reports/project_gate_latest.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `*`. Its target helper is `checked_mul_i64`.

### 041. `py_int_sub_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: binary_operation, operator: -, operand_type: int` → `kind: checked_i64_helper, helper: checked_sub_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: all operands are exact Python int values, not bool; all inputs and successful results remain within signed i64. Preconditions: evaluation order is left-to-right; overflow is a declared fail-closed INTEGER_OVERFLOW boundary. Unsupported boundary: arbitrary-precision result or intermediate outside signed i64; non-int operand; implicit bool-as-int coercion.
- **Evidence references:** reports/PASS_07A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_07a_host_evidence_audit.json; .converter-work/pass07_hostverify_p2r_003/rust_candidate/conversion_map.json; .converter-work/pass07_hostverify_p2r_003/evidence/parity.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `-`. Its target helper is `checked_sub_i64`.

### 042. `py_list_bool_compare_eq_to_rs_slice_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: list[bool], operator: ==` → `kind: comparison, operand_type: &[bool], operator: ==` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact list[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_12_list_bool_eq/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_12_list_bool_eq/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_12_list_bool_eq/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_12_list_bool_eq/parity.json; reports/pass_13_rule_evidence/py_list_bool_compare_eq_to_rs_slice_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 043. `py_list_bool_compare_lt_to_rs_slice_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: list[bool], operator: <` → `kind: comparison, operand_type: &[bool], operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact list[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_14_list_bool_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_14_list_bool_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_14_list_bool_lt/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_14_list_bool_lt/parity.json; reports/pass_13_rule_evidence/py_list_bool_compare_lt_to_rs_slice_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 044. `py_list_bool_compare_ne_to_rs_slice_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: list[bool], operator: !=` → `kind: comparison, operand_type: &[bool], operator: !=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact list[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_13_list_bool_ne/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_13_list_bool_ne/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_13_list_bool_ne/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_13_list_bool_ne/parity.json; reports/pass_13_rule_evidence/py_list_bool_compare_ne_to_rs_slice_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 045. `py_list_bool_index_checked_to_rs_slice_bool_v1`
- **Direction, mapping, and status:** `python_to_rust` — `element_type: bool, kind: checked_list_index` → `helper: py_index_bool, kind: checked_list_index_helper` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: collection is exact list[bool]; index is exact signed i64. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_16_list_bool_index/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_16_list_bool_index/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_16_list_bool_index/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_16_list_bool_index/parity.json; reports/pass_13_rule_evidence/py_list_bool_index_checked_to_rs_slice_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its target helper is `py_index_bool`.

### 046. `py_list_int_compare_eq_to_rs_slice_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: list[int], operator: ==` → `kind: comparison, operand_type: &[i64], operator: ==` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact list[int]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_07_list_int_eq/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_07_list_int_eq/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_07_list_int_eq/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_07_list_int_eq/parity.json; reports/pass_13_rule_evidence/py_list_int_compare_eq_to_rs_slice_i64_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 047. `py_list_int_compare_lt_to_rs_slice_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: list[int], operator: <` → `kind: comparison, operand_type: &[i64], operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact list[int]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_09_list_int_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_09_list_int_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_09_list_int_lt/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_09_list_int_lt/parity.json; reports/pass_13_rule_evidence/py_list_int_compare_lt_to_rs_slice_i64_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 048. `py_list_int_compare_ne_to_rs_slice_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: comparison, operand_type: list[int], operator: !=` → `kind: comparison, operand_type: &[i64], operator: !=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact list[int]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_08_list_int_ne/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_08_list_int_ne/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_08_list_int_ne/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_08_list_int_ne/parity.json; reports/pass_13_rule_evidence/py_list_int_compare_ne_to_rs_slice_i64_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 049. `py_list_int_index_checked_to_rs_slice_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `element_type: int, kind: checked_list_index` → `helper: py_index_i64, kind: checked_list_index_helper` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: collection is exact list[int]; index is exact signed i64. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_11_list_int_index/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_11_list_int_index/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_11_list_int_index/generated_rust_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/python_to_rust/p2r_11_list_int_index/parity.json; reports/pass_13_rule_evidence/py_list_int_index_checked_to_rs_slice_i64_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its target helper is `py_index_i64`.

### 050. `py_mod_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: binary_operation, operator: %, operand_type: int` → `kind: checked_i64_helper, helper: py_mod_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: all operands are exact Python int values, not bool; all inputs and successful results remain within signed i64. Preconditions: evaluation order is left-to-right; overflow is a declared fail-closed INTEGER_OVERFLOW boundary. Unsupported boundary: divisor is zero; i64::MIN modulo -1 is treated as INTEGER_OVERFLOW to match checked division domain; non-int operand; implicit bool-as-int coercion.
- **Evidence references:** reports/PASS_07A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_07a_host_evidence_audit.json; .converter-work/pass07_hostverify_p2r_003/rust_candidate/conversion_map.json; .converter-work/pass07_hostverify_p2r_003/evidence/parity.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `%`. Its target helper is `py_mod_i64`.

### 051. `py_parameter_bool_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: parameter, type: bool` → `kind: parameter, type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_parameter_bool_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 052. `py_parameter_int_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: parameter, type: int` → `kind: parameter, type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_parameter_int_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 053. `py_parameter_list_bool_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: parameter, type: list[bool]` → `kind: parameter, type: &[bool]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_parameter_list_bool_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 054. `py_parameter_list_int_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: parameter, type: list[int]` → `kind: parameter, type: &[i64]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_parameter_list_int_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 055. `py_return_statement_bool_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: return_statement, value_type: bool` → `kind: return_statement, value_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_return_statement_bool_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 056. `py_return_statement_int_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: return_statement, value_type: int` → `kind: return_statement, value_type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_return_statement_int_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 057. `py_return_type_bool_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: return_type, type: bool` → `kind: return_type, type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_return_type_bool_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 058. `py_return_type_int_to_rs_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: return_type, type: int` → `kind: return_type, type: i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/py_return_type_int_to_rs_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature.

### 059. `py_unary_neg_checked_i64_v1`
- **Direction, mapping, and status:** `python_to_rust` — `kind: unary_operation, operator: -, operand_type: int` → `kind: checked_i64_helper, helper: checked_neg_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: all operands are exact Python int values, not bool; all inputs and successful results remain within signed i64. Preconditions: evaluation order is left-to-right; overflow is a declared fail-closed INTEGER_OVERFLOW boundary. Unsupported boundary: operand is i64::MIN; non-int operand; implicit bool-as-int coercion.
- **Evidence references:** reports/PASS_06_IMPLEMENTATION_REPORT.md; reports/pass_06_fixture_003_experiment.json; reports/PASS_09A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_09a_host_evidence_audit.json; tests/fixtures/python_to_rust/004_negate_if/program.py.
- **Chapter interpretation:** This is one narrow deterministic capability in the Python source into Rust output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `-`. Its target helper is `checked_neg_i64`.

### 060. `rs_assignment_initialize_bool_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: assignment, phase: initialize, value_type: bool` → `kind: assignment, phase: initialize, value_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_assignment_initialize_bool_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 061. `rs_assignment_initialize_i64_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: assignment, phase: initialize, value_type: i64` → `kind: assignment, phase: initialize, value_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_assignment_initialize_i64_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 062. `rs_assignment_reassign_bool_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: assignment, phase: reassign, value_type: bool` → `kind: assignment, phase: reassign, value_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_assignment_reassign_bool_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 063. `rs_assignment_reassign_i64_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: assignment, phase: reassign, value_type: i64` → `kind: assignment, phase: reassign, value_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_assignment_reassign_i64_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 064. `rs_bool_and_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: logical_operation, operand_type: bool, operator: &&` → `kind: logical_operation, operand_type: bool, operator: and` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool expressions without effects. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_01_bool_and/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_01_bool_and/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_01_bool_and/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_01_bool_and/parity.json; reports/pass_13_rule_evidence/rs_bool_and_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `&&`.

### 065. `rs_bool_compare_eq_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: ==, operand_type: bool` → `kind: comparison, operator: ==, operand_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_bool_compare_eq_to_py_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 066. `rs_bool_compare_gt_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: bool, operator: >` → `kind: comparison, operand_type: bool, operator: >` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_05_bool_gt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_05_bool_gt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_05_bool_gt/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_05_bool_gt/parity.json; reports/pass_13_rule_evidence/rs_bool_compare_gt_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>`.

### 067. `rs_bool_compare_gte_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: bool, operator: >=` → `kind: comparison, operand_type: bool, operator: >=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_06_bool_gte/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_06_bool_gte/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_06_bool_gte/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_06_bool_gte/parity.json; reports/pass_13_rule_evidence/rs_bool_compare_gte_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>=`.

### 068. `rs_bool_compare_lt_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: bool, operator: <` → `kind: comparison, operand_type: bool, operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_03_bool_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_03_bool_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_03_bool_lt/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_03_bool_lt/parity.json; reports/pass_13_rule_evidence/rs_bool_compare_lt_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 069. `rs_bool_compare_lte_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: bool, operator: <=` → `kind: comparison, operand_type: bool, operator: <=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool values. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_04_bool_lte/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_04_bool_lte/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_04_bool_lte/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_04_bool_lte/parity.json; reports/pass_13_rule_evidence/rs_bool_compare_lte_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<=`.

### 070. `rs_bool_compare_ne_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: !=, operand_type: bool` → `kind: comparison, operator: !=, operand_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_bool_compare_ne_to_py_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 071. `rs_bool_literal_false_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: literal, type: bool, category: false` → `kind: literal, type: bool, category: false` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_bool_literal_false_to_py_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 072. `rs_bool_literal_true_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: literal, type: bool, category: true` → `kind: literal, type: bool, category: true` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_bool_literal_true_to_py_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 073. `rs_bool_not_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: unary_operation, operator: !, operand_type: bool` → `kind: unary_operation, operator: not, operand_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_bool_not_to_py_bool_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!`.

### 074. `rs_bool_or_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: logical_operation, operand_type: bool, operator: ||` → `kind: logical_operation, operand_type: bool, operator: or` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact bool expressions without effects. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_02_bool_or/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_02_bool_or/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_02_bool_or/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_02_bool_or/parity.json; reports/pass_13_rule_evidence/rs_bool_or_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `||`.

### 075. `rs_checked_add_i64_to_py_i64_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: checked_i64_helper, helper: checked_add_i64, operand_type: i64` → `kind: python_checked_i64_helper, helper: _checked_add_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both Rust operands are i64; generated Python accepts exact int values only, never bool; successful result remains within signed i64. Preconditions: evaluation order is left-to-right; Rust panic marker CONVERTER_INTEGER_OVERFLOW maps to Python OverflowError with the same stable marker. Unsupported boundary: wrapping, saturating, overflowing, or unchecked Rust arithmetic; non-i64 operands; implicit Python bool-as-int coercion.
- **Evidence references:** reports/PASS_07_RUST_TO_PYTHON_FOUNDATION_REPORT.md; tests/fixtures/rust_to_python/001_calculate/oracle_manifest.json; tests/fixtures/rust_to_python/002_filter_sum/program.rs; tests/fixtures/rust_to_python/003_bounded_mix/program.rs; reports/pass_09a_host_evidence_audit.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its target helper is `_checked_add_i64`.

### 076. `rs_checked_mul_i64_to_py_i64_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: checked_i64_helper, helper: checked_mul_i64, operand_type: i64` → `kind: python_checked_i64_helper, helper: _checked_mul_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both Rust operands are i64; generated Python accepts exact int values only, never bool; successful result remains within signed i64. Preconditions: evaluation order is left-to-right; Rust panic marker CONVERTER_INTEGER_OVERFLOW maps to Python OverflowError with the same stable marker. Unsupported boundary: wrapping, saturating, overflowing, or unchecked Rust arithmetic; non-i64 operands; implicit Python bool-as-int coercion.
- **Evidence references:** reports/PASS_07_RUST_TO_PYTHON_FOUNDATION_REPORT.md; tests/fixtures/rust_to_python/001_calculate/oracle_manifest.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its target helper is `_checked_mul_i64`.

### 077. `rs_checked_neg_i64_to_py_i64_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: checked_i64_helper, helper: checked_neg_i64, operand_type: i64` → `kind: python_checked_i64_helper, helper: _checked_neg_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: the Rust operand is i64; generated Python accepts an exact int value only, never bool; successful result remains within signed i64. Preconditions: the operand is evaluated once; Rust panic marker CONVERTER_INTEGER_OVERFLOW maps to Python OverflowError with the same stable marker. Unsupported boundary: raw unary negation outside checked_neg_i64; operand is i64::MIN; non-i64 operand; implicit Python bool-as-int coercion.
- **Evidence references:** tests/unit/test_pass09_dictionary_expansion.py; reports/PASS_09_DICTIONARY_CAMPAIGN_REPORT.md; reports/pass_11_rule_evidence/rs_checked_neg_i64_to_py_i64_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its target helper is `_checked_neg_i64`.

### 078. `rs_checked_sub_i64_to_py_i64_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: checked_i64_helper, helper: checked_sub_i64, operand_type: i64` → `kind: python_checked_i64_helper, helper: _checked_sub_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both Rust operands are i64; generated Python accepts exact int values only, never bool; successful result remains within signed i64. Preconditions: evaluation order is left-to-right; Rust panic marker CONVERTER_INTEGER_OVERFLOW maps to Python OverflowError with the same stable marker. Unsupported boundary: wrapping, saturating, overflowing, or unchecked Rust subtraction; non-i64 operands; implicit Python bool-as-int coercion.
- **Evidence references:** tests/fixtures/rust_to_python/003_bounded_mix/program.rs; reports/PASS_09_DICTIONARY_CAMPAIGN_REPORT.md; reports/PASS_09A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_09a_host_evidence_audit.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its target helper is `_checked_sub_i64`.

### 079. `rs_for_range_start_stop_i64_to_py_range_v1`
- **Direction, mapping, and status:** `rust_to_python` — `form: start_stop, kind: range_for_statement` → `form: start_stop, kind: range_for_statement` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: Rust source uses an exact exclusive i64 range; no range-inclusive form. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_20_range_start_stop/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_20_range_start_stop/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_20_range_start_stop/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_20_range_start_stop/parity.json; reports/pass_13_rule_evidence/rs_for_range_start_stop_i64_to_py_range_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 080. `rs_for_range_stop_i64_to_py_range_v1`
- **Direction, mapping, and status:** `rust_to_python` — `form: stop, kind: range_for_statement` → `form: stop, kind: range_for_statement` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: Rust source uses an exact exclusive i64 range; no range-inclusive form. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_19_range_stop/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_19_range_stop/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_19_range_stop/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_19_range_stop/parity.json; reports/pass_13_rule_evidence/rs_for_range_stop_i64_to_py_range_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 081. `rs_for_slice_bool_to_py_iter_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: for_statement, iterable_type: &[bool]` → `kind: for_statement, iterable_type: list[bool]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_for_slice_bool_to_py_iter_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 082. `rs_for_slice_i64_to_py_iter_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: for_statement, iterable_type: &[i64]` → `kind: for_statement, iterable_type: list[int]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_for_slice_i64_to_py_iter_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 083. `rs_i64_chain_le_le_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: chained_comparison, operand_type: i64, operator: <=` → `kind: chained_comparison, operand_type: int, operator: <=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: two exact Rust comparisons joined by && with the same middle operand. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_18_chain_lte/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_18_chain_lte/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_18_chain_lte/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_18_chain_lte/parity.json; reports/pass_13_rule_evidence/rs_i64_chain_le_le_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<=`.

### 084. `rs_i64_chain_lt_lt_to_py_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: chained_comparison, operand_type: i64, operator: <` → `kind: chained_comparison, operand_type: int, operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: two exact Rust comparisons joined by && with the same middle operand. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_17_chain_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_17_chain_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_17_chain_lt/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_17_chain_lt/parity.json; reports/pass_13_rule_evidence/rs_i64_chain_lt_lt_to_py_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 085. `rs_i64_compare_eq_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: ==, operand_type: i64` → `kind: comparison, operator: ==, operand_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_compare_eq_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 086. `rs_i64_compare_ge_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: >=, operand_type: i64` → `kind: comparison, operator: >=, operand_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_compare_ge_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>=`.

### 087. `rs_i64_compare_gt_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: >, operand_type: i64` → `kind: comparison, operator: >, operand_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_compare_gt_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `>`.

### 088. `rs_i64_compare_le_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: <=, operand_type: i64` → `kind: comparison, operator: <=, operand_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_compare_le_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<=`.

### 089. `rs_i64_compare_lt_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: <, operand_type: i64` → `kind: comparison, operator: <, operand_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_compare_lt_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 090. `rs_i64_compare_ne_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operator: !=, operand_type: i64` → `kind: comparison, operator: !=, operand_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_compare_ne_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 091. `rs_i64_literal_negative_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: literal, type: i64, category: negative` → `kind: literal, type: int, category: negative` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_literal_negative_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 092. `rs_i64_literal_positive_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: literal, type: i64, category: positive` → `kind: literal, type: int, category: positive` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_literal_positive_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 093. `rs_i64_literal_zero_to_py_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: literal, type: i64, category: zero` → `kind: literal, type: int, category: zero` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_i64_literal_zero_to_py_int_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 094. `rs_if_with_else_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: if_statement, has_else: True` → `kind: if_statement, has_else: True` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_if_with_else_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 095. `rs_if_without_else_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: if_statement, has_else: False` → `kind: if_statement, has_else: False` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_if_without_else_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 096. `rs_parameter_bool_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: parameter, type: bool` → `kind: parameter, type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_parameter_bool_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 097. `rs_parameter_i64_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: parameter, type: i64` → `kind: parameter, type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_parameter_i64_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 098. `rs_parameter_slice_bool_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: parameter, type: &[bool]` → `kind: parameter, type: list[bool]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_parameter_slice_bool_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 099. `rs_parameter_slice_i64_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: parameter, type: &[i64]` → `kind: parameter, type: list[int]` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_parameter_slice_i64_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 100. `rs_py_floor_div_i64_to_py_i64_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: checked_i64_helper, helper: py_floor_div_i64, operand_type: i64` → `kind: python_checked_i64_helper, helper: _py_floor_div_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both Rust operands are i64; generated Python accepts exact int values only, never bool; successful result remains within signed i64. Preconditions: the Rust helper implements Python floor-division sign behavior; division by zero maps to ZeroDivisionError with CONVERTER_DIVISION_BY_ZERO; i64::MIN divided by -1 maps to OverflowError with CONVERTER_INTEGER_OVERFLOW. Unsupported boundary: raw Rust division; non-i64 operands; implicit Python bool-as-int coercion.
- **Evidence references:** tests/fixtures/rust_to_python/003_bounded_mix/program.rs; reports/PASS_09_DICTIONARY_CAMPAIGN_REPORT.md; reports/PASS_09A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_09a_host_evidence_audit.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its target helper is `_py_floor_div_i64`.

### 101. `rs_py_mod_i64_to_py_i64_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: checked_i64_helper, helper: py_mod_i64, operand_type: i64` → `kind: python_checked_i64_helper, helper: _py_mod_i64` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both Rust operands are i64; generated Python accepts exact int values only, never bool; successful result remains within signed i64. Preconditions: the Rust helper implements Python modulo sign behavior; division by zero maps to ZeroDivisionError with CONVERTER_DIVISION_BY_ZERO; i64::MIN modulo -1 follows the helper's checked-domain INTEGER_OVERFLOW contract. Unsupported boundary: raw Rust remainder; non-i64 operands; implicit Python bool-as-int coercion.
- **Evidence references:** tests/fixtures/rust_to_python/003_bounded_mix/program.rs; reports/PASS_09_DICTIONARY_CAMPAIGN_REPORT.md; reports/PASS_09A_HOST_EVIDENCE_CLOSURE_REPORT.md; reports/pass_09a_host_evidence_audit.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its target helper is `_py_mod_i64`.

### 102. `rs_return_statement_bool_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: return_statement, value_type: bool` → `kind: return_statement, value_type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_return_statement_bool_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 103. `rs_return_statement_i64_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: return_statement, value_type: i64` → `kind: return_statement, value_type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_return_statement_i64_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 104. `rs_return_type_bool_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: return_type, type: bool` → `kind: return_type, type: bool` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_return_type_bool_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 105. `rs_return_type_i64_to_py_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: return_type, type: i64` → `kind: return_type, type: int` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: exact typed experimental function-slice domain only. Preconditions: source frontend fully parses the exact construct; target generator emits the exact documented lowering. Unsupported boundary: general language support; implicit coercions; unparsed syntax or effects.
- **Evidence references:** reports/pass_11_rule_evidence/rs_return_type_i64_to_py_v1.json; reports/pass_11_structural_rule_evidence_audit.json; reports/pass_11_campaign_summary.v1.json; reports/pass_11_structural_rule_campaign_repaired_results.zip; reports/PASS_11_STRUCTURAL_RULE_CLOSURE_REPORT.md.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 106. `rs_slice_bool_compare_eq_to_py_list_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: &[bool], operator: ==` → `kind: comparison, operand_type: list[bool], operator: ==` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact &[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_12_list_bool_eq/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_12_list_bool_eq/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_12_list_bool_eq/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_12_list_bool_eq/parity.json; reports/pass_13_rule_evidence/rs_slice_bool_compare_eq_to_py_list_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 107. `rs_slice_bool_compare_lt_to_py_list_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: &[bool], operator: <` → `kind: comparison, operand_type: list[bool], operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact &[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_14_list_bool_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_14_list_bool_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_14_list_bool_lt/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_14_list_bool_lt/parity.json; reports/pass_13_rule_evidence/rs_slice_bool_compare_lt_to_py_list_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 108. `rs_slice_bool_compare_ne_to_py_list_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: &[bool], operator: !=` → `kind: comparison, operand_type: list[bool], operator: !=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact &[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_13_list_bool_ne/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_13_list_bool_ne/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_13_list_bool_ne/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_13_list_bool_ne/parity.json; reports/pass_13_rule_evidence/rs_slice_bool_compare_ne_to_py_list_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 109. `rs_slice_bool_index_checked_to_py_list_bool_v1`
- **Direction, mapping, and status:** `rust_to_python` — `element_type: bool, kind: checked_list_index` → `element_type: bool, kind: checked_list_index` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: collection is exact &[bool]; index is exact signed i64. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_16_list_bool_index/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_16_list_bool_index/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_16_list_bool_index/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_16_list_bool_index/parity.json; reports/pass_13_rule_evidence/rs_slice_bool_index_checked_to_py_list_bool_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 110. `rs_slice_contains_bool_to_py_bool_in_list_v1`
- **Direction, mapping, and status:** `rust_to_python` — `element_type: bool, kind: membership` → `element_type: bool, kind: membership` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: element is exact bool; collection is exact &[bool]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_15_bool_membership/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_15_bool_membership/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_15_bool_membership/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_15_bool_membership/parity.json; reports/pass_13_rule_evidence/rs_slice_contains_bool_to_py_bool_in_list_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 111. `rs_slice_contains_i64_to_py_int_in_list_v1`
- **Direction, mapping, and status:** `rust_to_python` — `element_type: i64, kind: membership` → `element_type: int, kind: membership` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: element is exact i64; collection is exact &[i64]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_10_int_membership/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_10_int_membership/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_10_int_membership/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_10_int_membership/parity.json; reports/pass_13_rule_evidence/rs_slice_contains_i64_to_py_int_in_list_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

### 112. `rs_slice_i64_compare_eq_to_py_list_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: &[i64], operator: ==` → `kind: comparison, operand_type: list[int], operator: ==` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact &[i64]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_07_list_int_eq/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_07_list_int_eq/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_07_list_int_eq/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_07_list_int_eq/parity.json; reports/pass_13_rule_evidence/rs_slice_i64_compare_eq_to_py_list_int_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `==`.

### 113. `rs_slice_i64_compare_lt_to_py_list_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: &[i64], operator: <` → `kind: comparison, operand_type: list[int], operator: <` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact &[i64]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_09_list_int_lt/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_09_list_int_lt/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_09_list_int_lt/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_09_list_int_lt/parity.json; reports/pass_13_rule_evidence/rs_slice_i64_compare_lt_to_py_list_int_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `<`.

### 114. `rs_slice_i64_compare_ne_to_py_list_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `kind: comparison, operand_type: &[i64], operator: !=` → `kind: comparison, operand_type: list[int], operator: !=` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: both operands are exact &[i64]. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_08_list_int_ne/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_08_list_int_ne/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_08_list_int_ne/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_08_list_int_ne/parity.json; reports/pass_13_rule_evidence/rs_slice_i64_compare_ne_to_py_list_int_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature. Its exact source operator is `!=`.

### 115. `rs_slice_i64_index_checked_to_py_list_int_v1`
- **Direction, mapping, and status:** `rust_to_python` — `element_type: i64, kind: checked_list_index` → `element_type: int, kind: checked_list_index` — `FIXTURE_EVIDENCED`.
- **Contract:** Types: collection is exact &[i64]; index is exact signed i64. Preconditions: exact documented Pass 13 candidate form only; frontend parsed the complete form without fallback; all values remain in the documented signed-i64/bool/list subset. Unsupported boundary: general language support; implicit coercions or bool/int mixing; unparsed syntax, effects, ownership, dependencies, async, unsafe, or concurrency.
- **Evidence references:** .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_11_list_int_index/fixture_definition.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_11_list_int_index/pre_conversion_hashes.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_11_list_int_index/generated_python_candidate/conversion_map.json; .converter-work/pass13_full_evidence_2026-08-04/attempt_01_full_candidate_evidence/rust_to_python/r2p_11_list_int_index/parity.json; reports/pass_13_rule_evidence/rs_slice_i64_index_checked_to_py_list_int_v1.json; reports/pass_13_candidate_evidence_audit.json; reports/pass_13_promotion_record.json; reports/pass_13_promotion_path_repair.json.
- **Chapter interpretation:** This is one narrow deterministic capability in the Rust source into Python output profile; it must not be read as general support for the surrounding language feature.

## External reviewer checklist

- Treat every rule as an exact bounded claim, not as general language support.
- Ask whether the retained evidence includes native build/test/parity for the exact rule you are evaluating.
- Keep accepted, failed, unsupported, and missing-toolchain outcomes separate.
- Do not infer trusted status or release readiness from the rule count alone.
- Use the next campaign result to decide whether to expand, repair, narrow, or revise the profile.

## Source records in the full workspace

- `project_state.v1.json`
- `translation_dictionary/registry.v2.json`
- `translation_dictionary/support_matrix.v1.json`
- `translation_dictionary/verification_milestone.v1.json`
- `reports/pass_13_promotion_record.json`
- `reports/pass_13_candidate_evidence_audit.json`
- `reports/PASS_13_HELD_OUT_EVALUATION_REPORT.md`
- `reports/pass_13_held_out_evaluation_audit.json`
