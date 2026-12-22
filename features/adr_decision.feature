Feature: The classic ADR is written and approved through gz adr
  A classic ADR records one architecture decision, ADR-nnnn-<slug>, as editions under
  docs/design/decisions/; it is proposed until the operator approves one committed edition,
  which alone makes it Current, and its state is read from the ledger (requirements model
  § 13.1; docs/governance/harbor-classic-adr-change-order.md § The settled design).

  Scenario: the adr group lists the classic ADR's verbs
    When I run the gz command "adr --help"
    Then the command exits with code 0
    And the output contains "new"
    And the output contains "revise"
    And the output contains "approve"
    And the output contains "retire"
    And the output contains "show"

  Scenario: new writes a proposed decision as its first edition
    Given the workspace is initialized
    When I run the gz command "adr new --title Ledger-first --slug ledger-first"
    Then the command exits with code 0
    And the output contains "Wrote ADR-0001-ledger-first, proposed, edition 001"
    And the file "docs/design/decisions/ADR-0001-001-ledger-first.md" contains "state: proposed"
    And the file "docs/design/decisions/ADR-0001-001-ledger-first.md" contains "approved_by: null"

  Scenario: a slug that is not a slug is a user error
    Given the workspace is initialized
    When I run the gz command "adr new --title Ledger-first --slug Bad_Slug"
    Then the command exits with code 1
    And the output contains "is not a slug"
    And the file "docs/design/decisions/ADR-0001-001-ledger-first.md" does not exist

  Scenario: approve refuses an edition that is not committed
    Given the workspace is initialized
    When I run the gz command "adr new --title Ledger-first --slug ledger-first"
    And I run the gz command "adr approve ADR-0001 --edition 001 --attestor g0 --operator-text Approved."
    Then the command exits with code 3
    And the output contains "is not committed as it stands"
    And the file "docs/design/decisions/ADR-0001-001-ledger-first.md" contains "state: proposed"

  Scenario: show reports the state the ledger holds
    Given the workspace is initialized
    When I run the gz command "adr new --title Ledger-first --slug ledger-first"
    And I run the gz command "adr show ADR-0001"
    Then the command exits with code 0
    And the output contains "state: proposed"
    And the output contains "editions: ADR-0001-001"
    And the output contains "decides: no ASR names it in decided_by"

  Scenario: show names a decision that is not on disk as a user error
    Given the workspace is initialized
    When I run the gz command "adr show ADR-0009"
    Then the command exits with code 1
    And the output contains "names no ADR under docs/design/decisions/"
