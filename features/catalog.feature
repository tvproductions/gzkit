Feature: The requirements catalog is written through gz catalog
  A capability is written to the requirements catalog on the operator's word, taking a
  name and a scope, its code the family's next (RP-11 ruling 7); an outcome is admitted
  under a capability the catalog holds (ruling 1, docs/governance/harbor-ro11-intake.md).

  Scenario: the catalog group lists the capability verb
    When I run the gz command "catalog --help"
    Then the command exits with code 0
    And the output contains "capability"
    And the output contains "admit"
    And the output contains "req"
    And the output contains "transition"
    And the output contains "approve"
    And the output contains "edit"
    And the output contains "reopen"
    And the output contains "withdraw"

  Scenario: a family's first capability takes its number one
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog capability --family SES --name resume --scope One."
    Then the command exits with code 0
    And the output contains "Wrote capability SES1"

  Scenario: a family the legend does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog capability --family XYZ --name resume --scope One."
    Then the command exits with code 1
    And the output contains "is not a family data/catalog/families.json holds"

  Scenario: an outcome under a capability the catalog does not hold is refused
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog admit --capability SES9 --slug resume --statement One. --owner g0 --source operator:2026-12-21T05:35:22.914178+00:00 --module src/"
    Then the command exits with code 3
    And the output contains "is not in data/catalog/capabilities.json"

  Scenario: a REQ into an outcome the catalog does not hold is a user error
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog req --outcome OUT-0009 --slug stray --statement One. --criterion s|o|e --kind BEHAVIOR"
    Then the command exits with code 1
    And the output contains "is no outcome data/catalog/outcomes.json holds"

  Scenario: a record the catalog does not hold is not edited
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog edit OUT-0009 --field owner --value crew --editor agent --approver g0"
    Then the command exits with code 1
    And the output contains "is no outcome or requirement data/catalog/ holds"

  Scenario: an edit names who approved it
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog edit OUT-0009 --field owner --value crew --editor agent"
    Then the command exits with code 1
    And the output contains "An edit needs --approver"

  Scenario: an outcome the catalog does not hold cannot move
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog transition OUT-0009 --to designing --operator-text Go."
    Then the command exits with code 1
    And the output contains "is no outcome data/catalog/outcomes.json holds"

  Scenario: an approval names its committed specification
    Given the workspace is initialized
    And the requirements catalog is seeded
    When I run the gz command "catalog approve OUT-0001 --specification design.md --attestor g0 --operator-text Approved."
    Then the command exits with code 3
    And the output contains "is not docs/design/outcomes/<file>.md"
