Feature: Acceptance proof survives legitimate repair without hiding defects
  Real disposable projects exercise proof recording, persistence, and consumers.
  Reviewer transport fixtures are synthetic; their judgments are test inputs.

  Scenario: Equivalent execution and independent repair closure reach attestation request
    Given a disposable acceptance project
    When a required finding is repaired and independently closed
    Then equivalent proof reexecution preserves readiness through reload
    And the real ceremony requests human attestation
    And both CLI entrypoints report ready with successful process exits

  Scenario: A failed test run is no proof and the command stops
    Given a disposable acceptance project
    When a failed test run is offered as proof
    Then no proof is recorded and the failed test is named
