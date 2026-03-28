# Authentication & Authorization — Complete Learning Guide

> **Goal:** Understand the difference between authentication and authorization, when to use each approach, and how to apply them effectively in real systems.

---

## Table of Contents

1. [Core Concepts](#1-core-concepts)
2. [Authentication Types](#2-authentication-types)
   - [Basic Authentication](#21-basic-authentication)
   - [Token-based (JWT)](#22-token-based-authentication-jwt)
   - [Session-based](#23-session-based-authentication)
   - [API Key](#24-api-key-authentication)
   - [OAuth 2.0](#25-oauth-20)
   - [Multi-Factor (MFA)](#26-multi-factor-authentication-mfa)
   - [Certificate-based (mTLS)](#27-certificate-based-mtls)
3. [Authorization Types](#3-authorization-types)
   - [RBAC](#31-rbac--role-based-access-control)
   - [ABAC](#32-abac--attribute-based-access-control)
   - [ACL](#33-acl--access-control-list)
   - [PBAC](#34-pbac--policy-based-access-control)
   - [DAC & MAC](#35-dac--mac)
   - [ReBAC](#36-rebac--relationship-based-access-control)
4. [How They Work Together](#4-how-they-work-together)
5. [Comparison Tables](#5-comparison-tables)
6. [Common Mistakes](#6-common-mistakes)

---

## 1. Core Concepts

| Term | Question It Answers | Example |
|---|---|---|
| **Authentication (AuthN)** | *Who are you?* | Login with username + password |
| **Authorization (AuthZ)** | *What are you allowed to do?* | Can this user delete records? |

> **Key rule:** Authentication always comes first. You cannot authorize someone whose identity is unknown.

**The flow in every system:**

```
User Request → [Authentication] → Identity Confirmed → [Authorization] → Access Granted / Denied
```

**HTTP status codes to know:**
- `401 Unauthorized` — Identity is missing or invalid → authentication failed
- `403 Forbidden` — Identity is known, but permission is denied → authorization failed

---

## 2. Authentication Types

### 2.1 Basic Authentication

**What it is:** The client sends a `username:password` string encoded in Base64 on every HTTP request inside the `Authorization` header.

**When to use:** Internal tools, simple scripts, local development, or quick prototyping. Always pair with HTTPS.

**When NOT to use:** Public-facing APIs or production consumer apps — credentials travel with every single request.

**Key points:**
- Base64 is **not** encryption — it is trivially reversible
- Credentials must be re-sent on every request (no session concept)
- HTTPS is mandatory to prevent credentials being exposed in transit
- No built-in expiry or revocation mechanism

---

### 2.2 Token-based Authentication (JWT)

**What it is:** After a successful login, the server issues a signed JSON Web Token. The client stores this token and attaches it to every subsequent request. The server verifies the signature without any database lookup.

**JWT structure:** Three Base64-encoded JSON sections separated by dots.

```
header.payload.signature
```

- **Header** — algorithm used (e.g. HS256)
- **Payload** — claims: user ID, role, expiry, issued-at
- **Signature** — cryptographic proof the token hasn't been tampered with

**When to use:** REST APIs, mobile apps, microservices, single-page apps, and any stateless architecture.

**Pros:**
- Stateless — the server stores nothing between requests
- Fast — no database hit on every request
- Portable — works seamlessly across services and domains

**Cons:**
- Difficult to revoke before the expiry time
- Payload is readable by anyone (signed, not encrypted)
- Requires short expiry windows combined with refresh tokens

---

### 2.3 Session-based Authentication

**What it is:** After login, the server creates a session record, stores it server-side (memory, database, or Redis), and sends a session ID to the client as a cookie. Every subsequent request carries that cookie, and the server looks up the matching session.

**When to use:** Traditional server-rendered web applications where the ability to instantly invalidate sessions is important.

| | Session-based | Token-based (JWT) |
|---|---|---|
| State stored on | Server | Client (inside the token) |
| Revocation | Instant — just delete the session | Hard — must wait for expiry |
| Scalability | Requires a shared session store | Stateless — scales horizontally |
| Best for | Traditional web apps | APIs, SPAs, mobile apps |

---

### 2.4 API Key Authentication

**What it is:** A static secret string the client includes with every request, usually in a custom header such as `X-API-Key`. The server looks it up to identify and authenticate the caller.

**When to use:** Machine-to-machine communication, public APIs, SDKs, and integrations where a human login flow makes no sense.

**Best practices:**
- Always hash stored keys — never save the raw key in your database
- Scope keys to the minimum permissions the client actually needs
- Support key rotation without requiring downtime
- Log all key usage for auditing and abuse detection
- Set expiry dates and force periodic rotation for sensitive integrations

---

### 2.5 OAuth 2.0

**What it is:** A delegation protocol that lets users grant a third-party application limited access to their account on another service — without sharing their password. "Login with Google" and "Login with GitHub" are built on OAuth 2.0 combined with OpenID Connect (for identity).

**The Authorization Code Flow (most secure):**

```
1. Your app redirects the user to the provider's login page
2. User logs in and approves the requested permissions (scopes)
3. Provider redirects back with a short-lived authorization code
4. Your app exchanges that code for an access token
5. Your app uses the access token to access the user's resources
```

**OAuth 2.0 Grant Types:**

| Grant Type | Use Case |
|---|---|
| Authorization Code | Web apps and mobile apps — the most secure flow |
| Client Credentials | Machine-to-machine — no user involved |
| Device Code | Smart TVs, CLI tools without a browser |
| Implicit | ❌ Deprecated — do not use |

**Key terms:**
- **Scope** — the specific permissions being requested (e.g. `read:email`, `repo`)
- **Access token** — short-lived token used to call protected APIs
- **Refresh token** — longer-lived token used to obtain new access tokens
- **OpenID Connect** — OAuth 2.0 extension that adds identity (who the user is, not just what they can access)

---

### 2.6 Multi-Factor Authentication (MFA)

**What it is:** Requiring more than one independent proof of identity before granting access. Each factor comes from a different category, so stealing one factor is not enough.

**The three factor categories:**

| Factor | Type | Examples |
|---|---|---|
| Something you **know** | Knowledge | Password, PIN, security question |
| Something you **have** | Possession | TOTP app, SMS code, hardware security key |
| Something you **are** | Inherence | Fingerprint, face ID, voice recognition |

**TOTP (Time-based One-Time Password)** is the most widely used second factor — the 6-digit rotating code generated by apps like Google Authenticator or Authy. It works by combining a shared secret with the current time.

**MFA setup flow:**
1. User enables MFA → server generates a unique secret
2. Secret is displayed as a QR code for the authenticator app to scan and store
3. At login: password is verified first, then the TOTP code is verified second

**Important considerations:**
- Always generate and store backup codes so users can recover access if they lose their device
- SMS-based MFA is better than nothing but is vulnerable to SIM-swapping attacks — prefer TOTP or hardware keys
- Enforce MFA for all admin and privileged accounts without exception

---

### 2.7 Certificate-based (mTLS)

**What it is:** Mutual TLS (mTLS) requires both the client and the server to present cryptographic certificates signed by a trusted Certificate Authority (CA). Unlike standard HTTPS where only the server proves its identity, mTLS authenticates both sides of the connection.

**When to use:** Zero-trust networks, Kubernetes service meshes (Istio, Linkerd), internal microservice communication, and high-security environments where infrastructure-level identity is required.

**How it compares to other methods:**

| Aspect | mTLS | JWT / API Key |
|---|---|---|
| Identity proof | Cryptographic certificate | Secret string |
| Revocation | Via Certificate Revocation List (CRL) or OCSP | Delete from DB / wait for expiry |
| Setup complexity | High (PKI infrastructure needed) | Low |
| Best for | Service-to-service (infra level) | User-to-service (app level) |

---

## 3. Authorization Types

### 3.1 RBAC — Role-Based Access Control

**What it is:** Users are assigned roles, and roles carry a defined set of permissions. To check access, the system looks up the user's role and checks whether that role includes the required permission.

**When to use:** The majority of web applications. It is the best default starting point for most teams.

**Example structure:**

```
viewer  →  read
editor  →  read, write
admin   →  read, write, delete, manage_users
```

**Pros:** Simple to understand, easy to audit, universally supported by frameworks.

**Cons:** Can become unwieldy with many roles; cannot express context-sensitive rules like "only your own records."

---

### 3.2 ABAC — Attribute-Based Access Control

**What it is:** Access decisions are made by evaluating attributes across three dimensions — the **user** (department, clearance level, location), the **resource** (classification, owner, sensitivity), and the **environment** (time of day, IP address, device type). All applicable rules must pass for access to be granted.

**When to use:** Complex enterprise policies that RBAC cannot express — for example: "engineers in the Berlin office can edit their own team's confidential documents, but only during business hours."

**Pros:** Extremely expressive and flexible; can model almost any real-world policy.

**Cons:** Complex to design, test, and debug; performance overhead when many attributes are evaluated per request.

---

### 3.3 ACL — Access Control List

**What it is:** Each resource carries its own explicit list of who can perform which actions on it. This is essentially how Google Docs sharing and Unix file permissions work.

**When to use:** File systems, document editors, or any system where sharing is per-resource and often user-controlled.

**Example structure:**

```
document_42:
  alice  →  read, write
  bob    →  read
  carol  →  read, write, delete
```

**Pros:** Extremely granular — precise control at the individual resource level.

**Cons:** Does not scale well — thousands of resources multiplied by thousands of users creates an enormous and difficult-to-manage permission matrix.

---

### 3.4 PBAC — Policy-Based Access Control

**What it is:** Access is governed by written, versioned policies that are evaluated by a dedicated policy engine at runtime. Policies are fully decoupled from application code and can be updated, audited, and tested independently. **Open Policy Agent (OPA)** is the most popular open-source policy engine for this model.

**When to use:** Compliance-heavy organizations (financial, healthcare, government) where access policies need to be independently auditable, versioned in source control, and managed by a dedicated security team.

**Pros:** Policies are auditable artifacts; can be changed without redeploying application code; supports complex multi-condition rules.

**Cons:** Adds significant operational complexity — requires running and maintaining a policy engine.

---

### 3.5 DAC & MAC

**DAC — Discretionary Access Control**

Resource owners decide who gets access and can optionally delegate that right to others. This is the most common model in everyday software.

- The owner of a resource can share it with anyone they choose
- Owners can grant others the ability to share further
- Flexible but dependent on users making responsible decisions
- Common in operating systems and document management platforms

**MAC — Mandatory Access Control**

The system enforces access based on security classification labels. Individual users cannot override or delegate access — the policy is set by the organization, not the user. Used primarily in government and military systems.

- Documents are labelled: Unclassified → Confidential → Secret → Top Secret
- Users have a clearance level assigned by the organization
- **Bell-LaPadula model:** you can **read down** (access docs at or below your clearance) but **write up** (only create docs at or above your level, preventing sensitive data from leaking downward)

---

### 3.6 ReBAC — Relationship-Based Access Control

**What it is:** Access is determined by traversing the relationship graph between users and resources. Rather than asking "what role does this user have?", it asks "what is this user's relationship to this specific resource?" Google's **Zanzibar** system — which powers Google Docs, Drive, and YouTube permissions — is the most famous real-world implementation.

**When to use:** Social platforms, collaboration tools, and any system where the permission model mirrors an organizational or social graph.

**Example relationship graph:**

```
alice   → owner  → document:report
team_A  → viewer → document:report
alice   → member → team_A
bob     → member → team_A

∴ bob can view document:report (inherited via membership in team_A)
```

**Pros:** Naturally models real-world org structures, team hierarchies, and sharing patterns.

**Cons:** Complex to implement correctly; recursive graph traversal can be expensive at scale without careful optimization.

---

## 4. How They Work Together

Authentication and authorization are always used in sequence — never in isolation.

**A typical request lifecycle:**

```
1. Client sends request with a credential (token, cookie, API key, certificate)
2. Auth middleware extracts and validates the credential        → Authentication
3. System identifies who the caller is and their attributes    → Identity established
4. System checks whether this identity has the needed access   → Authorization
5. Request is served (200) or rejected (401 / 403)
```

**They answer different questions and must be kept separate in your code:**

| Layer | Responsibility | Rejection Code |
|---|---|---|
| Authentication middleware | Is this credential valid? Do I know who this is? | `401 Unauthorized` |
| Authorization middleware | Does this identity have permission to do this? | `403 Forbidden` |

> A 401 says: *"I don't know who you are — please provide credentials."*
> A 403 says: *"I know who you are, but you're not allowed to do this."*

**Never mix the two concerns.** Authentication code should not make business permission decisions, and authorization code should not be re-validating credentials.

---

## 5. Comparison Tables

### Authentication Methods

| Method | Stateful? | Revocable? | Best For |
|---|---|---|---|
| Basic Auth | No | No | Dev tools, internal scripts |
| API Key | No | Yes (DB lookup) | M2M, public APIs, SDKs |
| Session | Yes (server) | Instant | Traditional server-rendered web apps |
| JWT | No | Hard (wait for expiry) | REST APIs, SPAs, mobile apps |
| OAuth 2.0 | Delegated | Yes | Social login, third-party access delegation |
| MFA | Depends on base method | Depends | Additional security layer on top of any method |
| mTLS | No | Yes (CRL / OCSP) | Zero-trust networks, service mesh |

### Authorization Models

| Model | Complexity | Flexibility | Best For |
|---|---|---|---|
| ACL | Low | Per-resource | File sharing, document editors |
| RBAC | Low–Medium | Role-level | Most web applications — best default |
| DAC | Low | Owner-controlled | User-driven sharing models |
| MAC | Medium | System-controlled | Government, military, high-security |
| ABAC | High | Very high | Complex enterprise and context-sensitive policies |
| PBAC | High | Very high | Compliance-heavy, auditable policy environments |
| ReBAC | High | Graph-based | Social graphs, collaboration platforms |

---

## 6. Common Mistakes

| Mistake | Why It's a Problem | Correct Approach |
|---|---|---|
| Storing raw passwords | A DB leak immediately exposes all user passwords | Hash with `bcrypt` or `argon2` — never store plaintext |
| Storing raw API keys | Same exposure risk as raw passwords | Store a SHA-256 hash only; the raw key is shown once at creation |
| JWT with no expiry | A stolen token works forever | Always set a short `exp`; pair with refresh tokens |
| Basic auth over HTTP | Credentials are fully visible in transit | HTTPS is non-negotiable for any credential transmission |
| Sensitive data in JWT payload | The payload is Base64-encoded, not encrypted | JWT is signed only — never put secrets, PII, or sensitive data in the payload |
| Enforcing auth only on the front-end | Client-side checks can be trivially bypassed by anyone with a browser | Always enforce authentication and authorization on the server |
| No MFA for admin accounts | A single leaked password compromises the entire system | Require MFA for all privileged and admin roles, no exceptions |
| Overly broad permissions | Violates least-privilege; increases blast radius of a compromise | Grant only the minimum permissions required for the task |
| Using the same key/secret across environments | A dev credential leak can compromise production | Use separate credentials per environment (dev, staging, prod) |
| Not logging auth events | No visibility into failed logins, unusual access, or key abuse | Log all authentication attempts and authorization failures for auditing |

---

*For systems handling sensitive or regulated data, always work with your security team and align with applicable compliance standards such as SOC 2, ISO 27001, HIPAA, or GDPR.*