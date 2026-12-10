Feature: Return to service packages
  As the operator taking the vessel out of service
  I want every opening of the flag to have a return to service package on record
  So that why it opened, and what returns it to service, is never prose alone
  (W32; contract § Rulings of 2026-12-10, act 4).

  Scenario: the mx group offers rts with new, carry and bind
    When I run the gz command "mx rts --help"
    Then the command exits with code 0
    And the output contains "carry"
    And the output contains "bind"

  Scenario: a scheduled check's package is written with the first number
    When I run the gz command "init --no-skeleton"
    And I run the gz command "mx rts new --slug c-check --why Scheduled --check C"
    Then the command exits with code 0
    And the output contains "Wrote RTS-0001-c-check"

  Scenario: bind refuses when no session is open
    When I run the gz command "init --no-skeleton"
    And I run the gz command "mx rts new --slug c-check --why Scheduled --check C"
    And I run the gz command "mx rts bind RTS-0001 --attestor g0 --operator-text go"
    Then the command exits with code 1
    And the output contains "No MX session is open"
