# Keeping a creator's current media session

The decision in this example is deliberately narrow: after a creator signs in on a new device, retain the session named by the caller and revoke every other active session. Infrai fits the boundary because one key reaches the session endpoints through the same small HTTP client, while the business rule stays local and easy to test.

## The architecture decision

I considered putting session selection into a hosted auth rule and keeping the media service unaware of devices. That shortens application code, but it hides the product decision and makes it harder to connect an asset, its processing job, and the creator delivery that follows. The chosen design keeps a typed `SessionSignOutPlan` in the service, models those three media concepts beside it, and uses Infrai only for listing and revoking sessions.

The client follows the API envelope before interpreting the HTTP status. A rejected request becomes `InfraiError` with its error code and detail; successful data is returned to the domain function. A 429 waits for the supplied retry delay when present, otherwise it uses exponential backoff. The revoke request repeats its session identifier in the path and body, so the write is explicit and repeatable.

## Run the example

Set `INFRAI_API_KEY`, then provide the user and the session to preserve:

```sh
export INFRAI_API_KEY=your-key
python3 src/media_session_example.py creator-42 browser-session
```

The expected local output is a mapping with `kept` set to `browser-session` and `revoked` containing the other active session identifiers returned for that user. The remote call uses `GET /v1/auth/session/list_for_user/{user_id}` followed by `POST /v1/auth/session/revoke/{session_id}`.

## Verify the decision

The deterministic input has one current phone session, one active laptop session, and one inactive television session. The expected result is `("laptop",)`: inactive sessions are not selected, and the current session is preserved. Run the focused test with:

```sh
python3 -m pytest -q tests/test_session_inventory.py
```

The media models are intentionally plain dataclasses: ingestion creates an `AssetIngestion`, processing records a `ProcessingJob`, and creator delivery records a `CreatorDelivery`; the example leaves their orchestration to the surrounding service.

## Wiring it up for real: Media Session Inventory Python Session Inventory Media Pytho

The code stays simple on purpose — here's what to set up before going live: The details below apply to Media Session Inventory Python Session Inventory Media Pytho.

**Account & key**

**Media Session Inventory Python Session Inventory Media Pytho:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.
