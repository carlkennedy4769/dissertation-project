// knnRecommendationTest.js - Unit tests for the recommendation engine
describe('KNN Recommendation Engine Tests', () => {
  it('should return correct number of properties when valid data submitted', () => {
    // Set up intercept BEFORE visiting the page
    cy.intercept('POST', 'http://127.0.0.1:5000/api/property/knnSearch', {
      fixture: 'knnResults.json'
    }).as('knnSearchRequest');
    
    cy.visit('/');
    cy.get('.custom-algorithm-button').click();
    
    // Add wait to ensure form is fully loaded
    cy.wait(1000);
    
    // Fill form with complete valid data
    cy.get('#local-authority').select('E08000012'); // Liverpool
    cy.get('.number-of-bedrooms-card').contains('2').click();
    cy.get('.epc-rating-card[data-rating="B"]').click();
    cy.get('.property-type-option').contains('House').click();
    cy.get('.distance-slider input[type="range"]')
        .as('rangeInput')
        .should('exist')
        .then(($input) => {
        const input = $input[0];
        input.stepUp(-5); // Increase by 5 steps
        cy.wrap(input)
            .trigger('input', { force: true })
            .trigger('change', { force: true });
});
    // Use force click for submit button
    cy.get('button[type="submit"]').click({force: true});
    
    // Add longer timeout for API request
    cy.wait('@knnSearchRequest', { timeout: 10000 }).then((interception) => {
      expect(interception.request.body).to.have.property('number_bedrooms', '2');
      expect(interception.request.body).to.have.property('current_energy_rating', 'B');
      expect(interception.request.body).to.have.property('property_type', 'House');
      expect(interception.request.body).to.have.property('maxDistance', '5');
    });
    
    // Verify results returned
    cy.get('.property-card').should('exist');
  });

  it('should handle network errors gracefully', () => {
    // Mock network failure
    cy.intercept('POST', 'http://127.0.0.1:5000/api/property/knnSearch', {
      statusCode: 500,
      body: { error: 'Server error' }
    }).as('serverError');
    
    cy.visit('/');
    cy.get('.custom-algorithm-button').click();
    cy.wait(1000);
    
    // Fill out form
    cy.get('#local-authority').select('E08000012');
    cy.get('.number-of-bedrooms-card').contains('2').click();
    cy.get('.epc-rating-card[data-rating="B"]').click();
    cy.get('.property-type-option').contains('House').click();
    cy.get('.university-option').first().click();
    
    
    // Use force click for submit button
    cy.get('button[type="submit"]').click({force: true});
    
    // Add longer timeout
    cy.wait('@serverError', { timeout: 10000 });
    
    // Check error state is displayed
    cy.get('.no-properties-message').should('be.visible');
  });
});