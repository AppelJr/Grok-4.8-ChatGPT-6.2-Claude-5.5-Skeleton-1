# SOVEREIGNTY LICENSE 2.2.3 — REVENUE TRIGGER AMENDMENT

**Document ID:** SOVEREIGNTY-LICENSE-2.2.3-AMENDMENT  
**Version:** 2.2.3  
**Document type:** Amendment to SOVEREIGNTY LICENSE 2.2.2  
**Status:** COUNSEL-REVIEW DRAFT — NOT EFFECTIVE — NOT AN EXECUTED COMMERCIAL GRANT  
**Base instrument:** SOVEREIGNTY LICENSE 2.2.2  
**Effective date:** None. This amendment becomes effective only after valid execution by the lawful Licensor and any required Licensee, and completion of the approval and authority conditions below.  
**Jurisdiction stated in base instrument:** New York, United States  
**Integrity:** Generate a SHA3-512 digest from the exact final published bytes after review. A digest does not establish ownership, authority, execution, or legal effectiveness.

> **Important boundary:** This amendment defines a revenue-event accounting trigger. It does not create a royalty percentage, fee, minimum, payment obligation, commercial license, or right to exploit materials. Those require a completed and validly executed Commercial Royalty Schedule (Schedule A) or separate commercial agreement, plus verified authority over the specifically identified Covered Materials.

## 1. Purpose and limited effect

1.1 This amendment is intended to clarify when a revenue-related event must be identified and recorded under Sections 8, 12, and 13 of SOVEREIGNTY LICENSE 2.2.2.

1.2 It supplements, and does not silently replace, the base instrument. All provisions of version 2.2.2 remain unchanged except to the extent a provision is expressly and validly amended by an executed copy of this amendment.

1.3 This document is a draft until the required authority, review, approval, and execution conditions are satisfied. Repository publication, a commit, a hash, a signature over a repository commit, or a SCAR record alone does not make this amendment effective.

1.4 No term in this amendment binds OpenAI, xAI, Anthropic, another provider, a third-party rights holder, or any other non-party.

## 2. Revenue Event

2.1 **Revenue Event** means a transaction-level event in which consideration is received or becomes contractually receivable by a commercial operator from a sale, subscription, license, deployment, hosted service, integration, distribution, or other monetized activity that is materially dependent on specifically identified Covered Materials.

2.2 A Revenue Event is an accounting and evidence classification. Recording one does not itself establish that the transaction is royalty-bearing, that the Licensor owns the relevant materials, or that the operator has accepted a commercial license.

2.3 Where a product or service combines Covered Materials with unrelated products, services, labor, provider services, or third-party materials, only the portion reasonably attributable to the Covered Materials may be considered. The attribution method must be documented in the executed Schedule A. Unrelated revenue must not be included solely because the same entity receives it.

2.4 Non-cash consideration, credits, bundled consideration, affiliate transactions, reseller transactions, and indirect monetization must be reported only to the extent and using the valuation method expressly defined in an executed Schedule A. No valuation method is implied by this amendment.

2.5 The same underlying transaction must be counted once. Passing through affiliates, resellers, payment processors, or accounting systems does not create duplicate Revenue Events or duplicate royalty calculations.

## 3. Revenue-triggered evidence and reporting

3.1 When an operator records a Revenue Event involving potentially Covered Materials, it should create an append-only commercial-event record containing, where lawfully available and necessary:

- event identifier and UTC timestamp;
- responsible reporting entity and approved counterparty reference;
- product or service and transaction reference;
- repository, artifact, path, revision, and artifact digest identifying the potentially Covered Materials;
- governing license version and exact document digest;
- ownership-manifest reference and its current verification status;
- commercial authorization and Schedule A reference, or an explicit indication that none exists;
- gross transaction amount and currency, if known;
- documented attribution method and attributable amount, if authorized and defined;
- permitted deductions and supporting accounting reference, if defined;
- previous-event digest, current-event digest, and result.

3.2 Records must minimize personal and confidential data. Do not place API keys, credentials, private keys, passwords, payment card data, bank account details, private memory, or unrelated customer data in SCAR or public repository artifacts.

3.3 Corrections must be appended as linked corrective records. Historical evidence must not be silently overwritten.

3.4 The absence of an evidence record does not create or extinguish a legal obligation. A hash or ledger entry proves only the integrity relationship within its stated scope; it does not independently prove ownership, authority, delivery, revenue, attribution, or truth.

## 4. Commercial authorization remains a separate gate

4.1 A Revenue Event does not authorize Commercial Exploitation. Commercial Exploitation remains disabled unless all of the following are satisfied:

- the lawful Licensor and its authority over each identified Covered Material are verified;
- third-party and upstream materials are excluded or separately authorized by their rights holders;
- the relevant repository paths, artifacts, and immutable revisions are identified in an ownership manifest;
- the commercial rights, territory, term, channels, intermediaries, and sublicensing permissions are expressly stated;
- Schedule A or a separate commercial agreement specifies the royalty model, rate or fee, attribution method, deductions, reporting, and payment terms;
- the required parties execute the applicable documents through authorized signatories; and
- any required counsel review and owner approval are complete.

4.2 No royalty percentage, usage rate, fixed fee, minimum, threshold, or payment amount is created by this amendment. A blank, omitted, or incomplete field means no rate or amount is agreed.

4.3 No commercial authorization arises from repository access, public availability, a fork, contribution, account administration, payment alone, an unsigned schedule, or publication of this amendment.

4.4 A commercial operator must not infer a right to continue or commence Commercial Exploitation merely because it has recorded a Revenue Event. If authorization is absent, the operator must obtain the required authorization before exercising commercial rights.

## 5. Attribution and exclusions

5.1 Attribution must be reasonable, documented, consistently applied, and limited to the economic value reasonably attributable to specifically identified Covered Materials.

5.2 OpenAI, xAI, Anthropic, and other provider subscription charges, API usage charges, model access fees, and third-party license fees are not automatically Sovereignty revenue or royalty-bearing property.

5.3 Provider-owned models, APIs, services, trademarks, documentation, and other provider materials remain excluded unless their lawful rights holders separately authorize the relevant rights. OpenAI Output or other AI-generated/AI-assisted output is not automatically a Contribution or Covered Material.

5.4 Contributor attribution does not itself create a royalty entitlement. Any contributor compensation, revenue share, or payment right requires a separate valid agreement identifying the beneficiary, covered contribution, calculation, and payment terms.

5.5 This amendment does not grant rights in any material for which the Licensor lacks documented ownership or licensing authority.

## 6. Reporting and payment

6.1 Reporting periods, statement contents, audit rights, payment deadlines, currency, deductions, refunds, chargebacks, taxes, credits, and payment method remain governed by the base instrument and the applicable executed Schedule A or commercial agreement.

6.2 The default quarterly reporting and payment provisions in the base instrument apply only where a valid commercial authorization makes them applicable. This amendment does not make an otherwise unauthorized transaction royalty-bearing.

6.3 Payment details must be exchanged through a secure, private channel and must not be committed to a public repository.

## 7. No retroactive modification

7.1 This amendment does not retroactively change an existing agreement, create a new payment obligation for a completed transaction, or increase an accrued royalty rate.

7.2 Existing commercial agreements remain governed by their stated terms unless amended by a separate valid agreement executed by the required parties.

7.3 Any prospective application must identify the effective date, applicable license version, covered materials, and executed commercial schedule.

## 8. Versioning, precedence, and execution

8.1 SOVEREIGNTY LICENSE 2.2.2 remains preserved as an immutable historical artifact. It must not be overwritten to incorporate this amendment.

8.2 If validly executed, this amendment is read together with version 2.2.2. If a conflict exists, this amendment controls only for the specific revenue-trigger and accounting provisions it expressly and validly amends; all other base-license provisions remain in force.

8.3 A later license version does not automatically amend this document or any existing commercial agreement.

8.4 The final executed artifact must identify the parties, authority evidence, execution date, effective date, exact base-license digest, exact amendment digest, and applicable Schedule A identifier and digest.

### Execution record — intentionally incomplete in this draft

**Licensor legal name:** NOT PROVIDED  
**Evidence of licensing authority:** NOT VERIFIED  
**Covered Materials manifest and digest:** NOT VERIFIED  
**Licensee:** NOT IDENTIFIED  
**Schedule A:** NOT EXECUTED  
**Royalty model and rate:** NOT AGREED  
**Counsel review:** PENDING  
**Owner approval:** PENDING  
**Execution signatures:** NONE  
**Effective status:** NOT EFFECTIVE

---

**End of SOVEREIGNTY LICENSE 2.2.3 — REVENUE TRIGGER AMENDMENT**

This draft is for legal review and negotiation. It must not be represented as an effective license or commercial authorization until the stated conditions are satisfied.
