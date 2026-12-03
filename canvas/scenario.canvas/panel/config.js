// Copyright (c) 2026 Scenario Inc. Licensed under the MIT License.
//
// Where the panel signs in and which API it calls. tools/canvas.py writes
// another copy of this file into a staging build; this one is production.
window.SCENARIO_CONFIG = {
  api: 'https://api.cloud.scenario.com/v1',
  issuer: 'https://clerk.scenario.com',
  clientId: 'U67CS7IbpZy0PPe0',
  scopes: 'openid profile email offline_access',
  app: 'https://app.scenario.com',
};
