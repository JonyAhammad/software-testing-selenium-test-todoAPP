const path = require('path');

describe('Todo App - add task', () => {
  it('adds a task and checks it appears', () => {
    // Visit by relative path from projectRoot so Cypress can load the local file
    cy.visit('index.html');
    cy.get("[data-test='task-input']").clear().type('Buy groceries');
    cy.get("[data-test='add-task-btn']").click();
    cy.get('#taskList').contains('Buy groceries').should('be.visible');
  });
});
