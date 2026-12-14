
# Requirements Traceability, Risk and Defect Register

## 1. Purpose

This document establishes traceability between business objectives, requirements, implementation components, architectural decisions and quality assurance evidence.

It also documents identified risks, delivery constraints and selected defects encountered during implementation.

## 2. Requirements Traceability Matrix

| Requirement | Business Objective | Implementation Component | Related ADRs | Test Cases | Status |
|---|---|---|---|---|---|
| FR-001 | BO-001 | notebooks/01_ingestion | ADR-001 to ADR-021 | TC-001 | Validated |
| FR-002 | BO-001, BO-006 | notebooks/01_ingestion, notebooks/02_bronze | ADR-001 to ADR-021 | TC-001 | Validated |
| FR-003 | BO-001 | notebooks/03_silver | ADR-001 to ADR-021 | TC-002 | Validated |
| FR-004 | BO-001 | notebooks/04_gold | ADR-024 to ADR-027 | TC-003 | Validated |
| FR-005 | BO-001, BO-002 | notebooks/04_gold | ADR-022, ADR-023, ADR-027 | TC-004 | Validated |
| FR-006 | BO-002 | notebooks/04_gold | ADR-028 to ADR-031 | TC-005 | Validated |
| FR-007 | BO-002, BO-003 | src/models, notebooks/05_forecasting | ADR-034, ADR-035, ADR-037, ADR-038, ADR-040, ADR-042 | TC-006, TC-007, TC-008 | Validated |
| FR-008 | BO-002, BO-006 | src/experiment_tracking.py | ADR-036, ADR-037 | TC-009 | Validated |
| FR-009 | BO-004, BO-005 | src/forecasting_results.py, src/delta_persistence.py | ADR-045 to ADR-048 | TC-011, TC-012, TC-018 | Validated |
| FR-010 | BO-005, BO-006 | src/forecasting_results.py, consolidation notebook | ADR-045, ADR-046, ADR-047, ADR-049 | TC-013, TC-014, TC-017, TC-025, TC-026 | Validated |
| FR-011 | BO-004, BO-005 | src/delta_persistence.py | ADR-048, ADR-049 | TC-019, TC-020 | Validated |
| FR-012 | BO-005, BO-006 | src/delta_persistence.py | ADR-048, ADR-049 | TC-021, TC-022 | Validated |
| FR-013 | BO-001, BO-004 | Incremental ingestion pipeline | Future design | Future tests | Planned |
| FR-014 | BO-004, BO-006 | Lakeflow Jobs | Future design | Future tests | Planned |
| FR-015 | BO-005 | SQL views and dashboard | Future design | UAT-001 to UAT-005 | Planned |

## 3. Non-Functional Requirements Traceability

| Requirement | Implementation / Control | Evidence | Status |
|---|---|---|---|
| NFR-001 | Explicit schemas and logical relationship validation | TC-002, TC-015, TC-016, TC-017 | Validated |
| NFR-002 | Controlled Delta snapshots and chronological evaluation | TC-006, TC-009 | Validated |
| NFR-003 | Insert-only MERGE and immutable payload protection | TC-019 to TC-023 | Validated for sequential execution |
| NFR-004 | MLflow lineage and Delta transaction history | TC-009, TC-023, TC-024 | Validated |
| NFR-005 | Shared Python modules and documented architecture | src/ and ADR documentation | Implemented |
| NFR-006 | Monthly XGBoost refitting and artifact reuse | TC-010, TC-011, TC-012 | Implemented |
| NFR-007 | Managed Gold Delta tables | TC-018 | Implemented |
| NFR-008 | Public economic datasets and exclusion of confidential client information | Source scope and project design | Implemented by scope |
| NFR-009 | Operational monitoring and scheduled workloads | Future orchestration layer | Planned |

## 4. Detailed Business Rule Traceability

| Requirement | Business Rule | Architecture Decision | Test Evidence |
|---|---|---|---|
| FR-009 | BR-RESULTS-001 | ADR-045 | TC-011 |
| FR-010 | BR-RESULTS-002 | ADR-045, ADR-046 | TC-013, TC-014 |
| NFR-001 | BR-RESULTS-003 | ADR-047 | TC-015, TC-016, TC-017 |
| FR-011 | BR-RESULTS-004 | ADR-048 | TC-019, TC-020 |
| FR-012 | BR-RESULTS-004 | ADR-048 | TC-021, TC-022 |
| NFR-003 | BR-RESULTS-005 | ADR-048, ADR-049 | TC-019 to TC-024 |
| FR-007 | BR-FORECAST-007 | ADR-042 | TC-007 |
| FR-007 | BR-FORECAST-008 | ADR-042, ADR-043 | TC-008 |

The complete technical business-rule mapping is maintained in `08_business_rules.md`.

## 5. Risk Assessment Method

Risks are assessed using qualitative likelihood and impact ratings.

- High: May compromise data reliability, delivery or business interpretation.
- Medium: May introduce operational limitations or require remediation.
- Low: Limited impact under the current project scope.

Ratings represent the author's portfolio risk assessment rather than a formal institutional risk evaluation.

## 6. Risk Register

| Risk ID | Risk | Likelihood | Impact | Mitigation / Control | Status |
|---|---|---|---|---|---|
| RSK-001 | External source API failure or format change | Medium | High | Preserve raw files, validate schemas and investigate source failures | Partially mitigated |
| RSK-002 | Historical economic data revisions | High | High | Record ingestion lineage and preserve controlled Delta snapshots | Partially mitigated |
| RSK-003 | Future information entering historical analysis | Medium | High | Release-date alignment, causal features and training target availability checks | Mitigated within implemented checks |
| RSK-004 | Duplicate historical result publication | Medium | High | Logical key validation and insert-only MERGE | Mitigated for sequential execution |
| RSK-005 | Conflicting results for an existing evaluation key | Medium | High | Immutable payload comparison and rejection | Mitigated |
| RSK-006 | Partial publication across two independent Delta transactions | Medium | High | Preflight validation and idempotent recovery design | Residual risk |
| RSK-007 | Concurrent pipeline writers | Low | High | Single-writer execution policy; future orchestration controls | Open |
| RSK-008 | Databricks computational resource constraints | Medium | Medium | Bounded forecasting scope and monthly XGBoost refitting | Mitigated within current scope |
| RSK-009 | Misinterpretation of retrospective model performance | Medium | High | Separate validation and test results; disclose statistical limitations | Partially mitigated |
| RSK-010 | Multiple eligible MLflow runs for the same evaluation combination | Medium | Medium | Reject ambiguous run selection | Mitigated for historical scope |
| RSK-011 | Loss of historical Delta versions through retention policies | Medium | High | Version lineage and documented retention dependency | Residual risk |
| RSK-012 | Business reporting does not satisfy intended user needs | Medium | Medium | Proposed UAT scenarios and future stakeholder acceptance | Open |
| RSK-013 | Incomplete historical publication-date evidence or source vintages | Medium | High | Preserve release-calendar provenance and document historical limitations | Residual risk |

## 7. Selected Implementation Defects

The following examples document issues actually encountered and resolved during independent development.

Severity classifications are retrospective assessments.

| Defect ID | Component | Observed Issue | Impact | Severity | Resolution | Retest Result | Status |
|---|---|---|---|---|---|---|---|
| DEF-001 | XGBoost module | ModuleNotFoundError for src.models.xgboost | Forecasting notebook could not import custom model | Medium | Moved the Python module into the correct src/models directory | Imports and forecasting smoke test passed | Resolved |
| DEF-002 | Results persistence notebook | NameError because importlib was not defined | Persistence utility import could not proceed | Low | Added explicit importlib import | Schema conversion and Delta publication completed | Resolved |
| DEF-003 | ARIMA forecasting | Optimizer convergence warnings on selected historical origins | Potential numerical reliability concern | Medium | Implemented fitting retries, captured diagnostics and performed analytical sensitivity assessment | Complete forecast coverage retained; residual warnings documented | Accepted limitation |

## 8. Detailed Defect Record

### DEF-001: Custom XGBoost Module Import Failure

**Affected component:** `notebooks/05_forecasting/07_xgboost`

**Related requirement:** FR-007

**Observed behavior:**

The notebook failed with:

`ModuleNotFoundError: No module named 'src.models.xgboost'`

**Expected behavior:**

The notebook should import the reusable XGBoost forecasting module from the project package.

**Root cause:**

The Python module had been created in an incorrect project directory.

**Corrective action:**

Move the module to `src/models/xgboost.py` and rerun the import validation.

**Retest evidence:**

- XGBoost version 3.4.1 imported.
- 50 engineered predictors generated.
- Three smoke-test model fits completed.
- 15 smoke-test predictions generated.
- Full evaluation subsequently produced 2,496 predictions.

**Resolution status:** Resolved.

## 9. Open Issues and Delivery Dependencies

| Issue ID | Description | Dependency / Next Action | Status |
|---|---|---|---|
| ISS-001 | Historical source ingestion is not yet incrementally orchestrated | Implement change detection and revision handling | Open |
| ISS-002 | Automated deployment workflow not yet implemented | Establish CI/CD and execution configuration | Open |
| ISS-003 | Business-facing consumption layer not yet completed | Develop analytical views and reporting interface | Open |
| ISS-004 | External business acceptance not performed | Execute proposed UAT with appropriate stakeholders | Open |
| ISS-005 | Future evaluation batches require explicit run approval policy | Define publication batch selection | Open |

## 10. Requirements Change Management

Proposed change control workflow:

1. Document the requested change and business rationale.
2. Identify impacted requirements and stakeholders.
3. Assess affected interfaces, data contracts and architectural decisions.
4. Evaluate delivery effort, dependencies and risks.
5. Update acceptance criteria and test scenarios.
6. Implement and validate the approved change.
7. Update traceability records and release documentation.

Architecture Decision Records document significant technical and scope decisions.

Git version history supports documentation and implementation change tracking.

Formal client approval workflows are not claimed for this independent project.

## 11. Responsible AI-Assisted Delivery

AI-assisted tools were used during portfolio development to support:

- Requirements and documentation drafting.
- Technical design exploration.
- Code generation and troubleshooting.
- Test scenario and edge-case identification.
- Analysis of implementation outputs.

Generated outputs were reviewed and refined against project requirements and actual execution results.

The portfolio uses public economic data.

Confidential employer or client datasets are outside the scope of this project.

AI-assisted drafting does not replace technical validation, accountable decision-making or formal stakeholder approval.

## 12. Related Documentation

- [Business Requirements](09_business_requirements.md)
- [Business Process and Data Flow](10_business_process_and_data_flow.md)
- [Test Plan and UAT](11_test_plan_and_uat.md)
- [Architecture Decisions](07_architecture_decisions.md)
- [Business Rules](08_business_rules.md)
