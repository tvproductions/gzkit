Feature: Work packages run through the gz wp verbs
  A work package's record is edited only through gz verbs, and its lifecycle and
  change ladder live in the ledger (drydock RO-5 tranche 2,
  docs/governance/harbor-ro5-work-packages.md).

  Scenario: the wp group lists every verb the operator named
    When I run the gz command "wp --help"
    Then the command exits with code 0
    And the output contains "initiate"
    And the output contains "freeze"
    And the output contains "close"
    And the output contains "change"

  Scenario: closing without the Gate 5 attestor is a usage error
    When I run the gz command "wp close RP-0001-x --decision proceed --residual-risk none --evidence E"
    Then the command exits with code 2

  Scenario: a legacy withdrawal without its human witness is a usage error
    When I run the gz command "wp withdraw-legacy OBPI-0.1.0-01 --reason r"
    Then the command exits with code 2

  Scenario: the runs report names what it reads
    When I run the gz command "wp runs --help"
    Then the command exits with code 0
    And the output contains "no marker is read"

  Scenario: an order the store does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp order show RO-0099-nothing"
    Then the command exits with code 1
    And the output contains "is not in data/catalog/orders.json"

  Scenario: freezing an order the store does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp order freeze RO-0099-nothing --baseline REQ-0001-stamp@1 --risk-note R --review-receipt V --evidence E"
    Then the command exits with code 1
    And the output contains "is not in data/catalog/orders.json"

  Scenario: commencing an order without its evidence is a usage error
    When I run the gz command "wp order commence RO-0001-x"
    Then the command exits with code 2

  Scenario: a repair requirement on a package the store does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp req new RP-0099-nothing --slug stamp --statement S. --criterion a|b|c --kind BEHAVIOR --problem-report 1"
    Then the command exits with code 1
    And the output contains "is not in data/catalog/work_packages.json"

  Scenario: issuing a tag with no MX session open is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp tag issue RO-0001-x --slug s --class Danger --surface path:README.md --position off --hazard H --removal-procedure R --source order-work --check-level C"
    Then the command exits with code 3
    And the output contains "No MX session is open"

  Scenario: hanging a tag from an unstamped call is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "mx rts new --slug check --why Scheduled --check D"
    And I run the gz command "mx enter --rts RTS-0001 --reason repair --attestor g0"
    And I run the gz command "wp tag hang TAG-0001-x --dispatch D-0000000000000000"
    Then the command exits with code 3
    And the output contains "This call is not stamped"

  Scenario: the maintenance record with no entry booked says none has been
    Given the workspace is initialized
    When I run the gz command "wp entry show"
    Then the command exits with code 0
    And the output contains "No entry has been booked."

  Scenario: booking a maintenance-record entry from an unstamped call is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "mx rts new --slug check --why Scheduled --check D"
    And I run the gz command "mx enter --rts RTS-0001 --reason repair --attestor g0"
    And I run the gz command "wp entry book --dispatch D-0000000000000000 --slug x --description d --before b --after a --witness w"
    Then the command exits with code 3
    And the output contains "This call is not stamped"

  Scenario: recording a discrepancy with no order is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "mx rts new --slug check --why Scheduled --check D"
    And I run the gz command "mx enter --rts RTS-0001 --reason repair --attestor g0"
    And I run the gz command "wp discrepancy record --slug x --grade blocks-return-to-service --source left-broken --description d"
    Then the command exits with code 3
    And the output contains "--order is required"

  Scenario: clearing a discrepancy not recorded is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "mx rts new --slug check --why Scheduled --check D"
    And I run the gz command "mx enter --rts RTS-0001 --reason repair --attestor g0"
    And I run the gz command "wp discrepancy clear DSC-0001-x --entry ENT-0001-x"
    Then the command exits with code 3
    And the output contains "is not recorded in the ledger"

  Scenario: authorizing a clearance with no MX session open is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp tag authorize TAG-0001-x"
    Then the command exits with code 3
    And the output contains "No MX session is open"

  Scenario: clearing a tag from an unstamped call is a policy breach
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "mx rts new --slug check --why Scheduled --check D"
    And I run the gz command "mx enter --rts RTS-0001 --reason repair --attestor g0"
    And I run the gz command "wp tag clear TAG-0001-x --dispatch D-0000000000000000 --position-found off"
    Then the command exits with code 3
    And the output contains "This call is not stamped"

  Scenario: a package the store does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp show RP-0099-nothing"
    Then the command exits with code 1
    And the output contains "is not in data/catalog/work_packages.json"

  Scenario: recording an issue close without its reviewer is a usage error
    When I run the gz command "wp resolve RP-0001-x 1183 --commit abc1234"
    Then the command exits with code 2

  Scenario: an issue close on a package the store does not hold is a user error
    When I run the gz command "wp resolve RP-0099-nothing 1183 --commit abc1234 --reviewer r"
    Then the command exits with code 1

  Scenario: recording evidence without an entry is a usage error
    When I run the gz command "wp evidence RP-0001-x"
    Then the command exits with code 2

  Scenario: acceptance on a package the store does not hold is blocked
    When I run the gz command "wp acceptance RP-0099-nothing status"
    Then the command exits with code 3

  Scenario: voiding a dispatch takes no order
    When I run the gz command "wp dispatch RP-0001-x --void D-0123456789abcdef --reason r --order RO-0001-y"
    Then the command exits with code 2
    And the output contains "it takes no --order"

  Scenario: accepting an order without its evidence is a usage error
    When I run the gz command "wp order accept RO-0001-x"
    Then the command exits with code 2

  Scenario: closing an order without the operator's words is a usage error
    When I run the gz command "wp order close RO-0001-x --decision proceed --attestor g0 --evidence E"
    Then the command exits with code 2
    And the output contains "--attestation-text"

  Scenario: closing an order the store does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "wp order close RO-0099-nothing --decision terminate --attestor g0 --attestation-text withdraw --evidence E"
    Then the command exits with code 1
    And the output contains "is not in data/catalog/orders.json"

  Scenario: an issue is no dispatch subject
    When I run the gz command "wp dispatch RP-0001-x --order RO-0001-y --role Implementer --model m --issue 1301"
    Then the command exits with code 2
    And the output contains "--issue"
