Feature: Capabilities are written through gz catalog capability
  A capability is written to the requirements catalog on the operator's word, taking a
  name and a scope, its code the family's next (RP-11 ruling 7,
  docs/governance/harbor-ro11-intake.md).

  Scenario: the catalog group lists the capability verb
    When I run the gz command "catalog --help"
    Then the command exits with code 0
    And the output contains "capability"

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
