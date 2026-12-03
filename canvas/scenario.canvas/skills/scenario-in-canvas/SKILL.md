---
description: Use Scenario in Unreal Canvas, by picking a Scenario model, bringing assets from the user's Scenario library onto the canvas, or sending cards back to it.
category: Scenario
tags: [scenario, generation, library, assets]
author: Scenario
---
# Scenario in Unreal Canvas

## Trigger and exclusions
Use when the user mentions Scenario, their Scenario library, team or credits. Also use when they ask for a picture, video, 3D model or sound made "with Scenario", or for assets "from Scenario" on the canvas. Do not use it for models of other providers, or for the user's local files.

## Authority and user intent
The user's request decides what to make, which assets to bring and what to send. This skill grants no permission to spend: a run of a Scenario model spends the user's Scenario credits, and the app asks the user before it spends. Never start a run the user did not ask for.

## Inspect-first prerequisites
Read the Scenario help page first (`search_help` "Scenario"). Check what the user already has before making anything new:
- the `credits` tool gives the credits left;
- `search-library` finds assets they made before;
- `list_models` lists the Scenario models in the Model menu, under "Extension: Scenario".

If a tool answers that the user is signed out, tell them to sign in, in the Scenario panel or in Settings ▸ Model providers.

## Decision procedure
1. Assets from Scenario: `search-library` with the user's words and a kind, then `add-to-canvas` with the ids they chose. Both are free.
2. Something new: pick the Scenario model that fits the kind, and set it on a generator card.
   - Images: GPT Image 2.5 Flare (fast, transparent backgrounds) or Sunburst (best quality), Gemini 3.1 (many references), Seedream 5.0 Pro (consistent sets), Scenario Skybox GPT (360 skies).
   - Video: P-Video 2 Pro (fast, low cost), Gemini Omni 1.1 Flash, Seedance 2.5 (best motion, higher cost).
   - 3D from text: Meshy 7.1, Tripo P2. 3D from a picture: Hunyuan 3D 3.1 Pro, Tripo 3.1.
   - Audio: ElevenLabs Sound Effects 2, ElevenLabs Music 2.5.

   Run one output first; run more only when the user asks.
3. Keeping work on Scenario: `send-to-scenario` with the card ids. It uploads each card's result to the user's Scenario library.

## Safety and cost boundaries
Searching, adding to the canvas, sending to Scenario and reading credits cost nothing. A model run costs credits: say which model and how many outputs before you start one, and keep to one output unless asked. Never sign the user in or out, and never ask for a key or a password.

## Verification contract
After `add-to-canvas`, the answer lists the new card ids: check they are on the canvas. After a run, check the card holds a result and no error. After `send-to-scenario`, report the new asset ids. Report a refusal as Scenario's own message (credits, access, a model Scenario does not have).

## Handoff and recovery
A signed-out answer: ask the user to sign in, then try again. A run that fails with "no such endpoint": that Scenario environment does not have the model, so suggest another one in the same list. Running out of credits: tell the user; the credits button in the Scenario panel opens Scenario's plans page.
