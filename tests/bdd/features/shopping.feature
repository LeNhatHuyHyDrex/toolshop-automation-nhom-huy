Feature: Buy a tool
  As a shopper
  I want to find a tool, put it in my cart and check the price
  So that I know what I will pay before checkout

  Scenario Outline: Find a product by search and add it to the cart
    Given I am on the home page
    When I search for "<keyword>"
    And I open the product "<product>"
    And I add it to the cart with quantity <quantity>
    And I open the cart
    Then the cart contains "<product>"
    And the line price equals the unit price times <quantity>
    And the cart total equals the sum of the line prices

    Examples:
      | keyword | product            | quantity |
      | pliers  | Combination Pliers | 2        |
      | hammer  | Claw Hammer        | 3        |
