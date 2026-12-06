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

## 9. Flexible pricing and equitable treatment

9.1 **Provider-specific commercial terms.** The parties may negotiate a separate Schedule A for each Licensee, provider relationship, product, service, deployment, or defined business unit. There is no universal rate, fixed minimum, or mandatory pricing tier. Different organizations may have different financial capacity, deployment scale, usage, risk, and commercial benefit.

9.2 **Permitted flexible structures.** A Schedule A may use a revenue percentage, metered usage fee, fixed fee, capped fee, graduated or volume-based tiers, introductory or evaluation period, hardship-adjusted rate, or a hybrid. A schedule may set a zero rate or waive a fee only when the parties expressly record that decision, its scope, duration, and any conditions. No option applies by default.

9.3 **Fair affordability assessment.** The parties should select terms in good faith, taking account of factors relevant to the transaction, such as the Licensee's size and financial capacity, covered deployment scope, actual usage, attributable revenue, expected commercial benefit, implementation burden, and the Licensor's reasonable costs and value contributed. A party may propose a smaller or staged commitment where a larger fee would prevent a viable deployment. The parties should apply materially similar criteria consistently to materially similar circumstances, while allowing justified differences to be documented.

9.4 **Proportionate evidence.** A Licensee need not disclose unrelated customer data, source code, credentials, personal data, or its entire financial records merely to request an affordability adjustment. The parties may use a good-faith declaration, redacted financial evidence, usage summaries, or a mutually acceptable independent accountant. Any evidence request must be reasonably necessary, proportionate, confidential, and limited to the pricing question.

9.5 **Transparent calculation.** Before signature, Schedule A must state the selected model, rate or fee, unit, measurement source, calculation example, thresholds, caps, minimums (or "None"), attribution method, permitted deductions, billing period, currency, rounding rule, and treatment of refunds, credits, discounts, taxes, chargebacks, and pass-through costs. A blank or ambiguous field is not a charge and must be resolved in writing before commercial authorization.

9.6 **No hidden or duplicate charges.** No fee may be imposed twice on the same economic activity merely because it is recorded under multiple events, entities, providers, affiliates, resellers, or accounting systems. The Schedule A must identify one responsible reporting party and the transaction level at which a fee accrues. Amounts already charged as a royalty on the same Covered Materials and same underlying transaction must be credited against any overlapping charge.

9.7 **No unilateral price changes.** Neither party may unilaterally change a rate, fee, measurement, deduction, threshold, cap, or pricing tier. A change requires a written amendment accepted by authorized representatives of both parties. Unless the parties expressly agree otherwise in a signed writing, a change applies prospectively only after its stated effective date and does not alter accrued amounts or completed transactions.

9.8 **No evasion or overreach.** A Licensee must not avoid an agreed fee by relabeling, splitting, bundling, routing, or shifting a covered transaction to an affiliate or intermediary where the economic substance remains the same. Equally, a Licensor must not expand the royalty base to unrelated products, services, provider charges, third-party materials, general company revenue, or activity outside the specifically identified Covered Materials and authorized scope. Any anti-avoidance adjustment must use the Schedule A's stated attribution method and may not create a new rate or broaden the grant.

9.9 **Renewal and hardship review.** A Schedule A may include periodic review dates and objective triggers for renegotiation, such as a material change in usage, deployment scope, financial capacity, or attributable revenue. A review does not itself change the existing terms. If the parties cannot agree to a proposed change, the current signed terms continue until expiry or termination under the agreement.

9.10 **Equal dealing and no coercive condition.** Neither party may condition an unrelated service, access right, payment, or approval on accepting an undisclosed or retroactive royalty. Each party may obtain independent legal and financial advice. No party is required to accept a commercial proposal; refusal to agree to a rate leaves commercial authorization ungranted but does not remove rights already granted for permitted noncommercial use.

9.11 **Good-faith dispute handling.** A party disputing a calculation must identify the disputed item, amount, period, and reason with reasonable detail. The parties must attempt a good-faith reconciliation. Undisputed amounts remain payable under the signed Schedule A. A disputed amount is not automatically waived, but neither party may represent an unverified estimate as an agreed debt. The governing agreement's dispute process controls if reconciliation fails.

## 10. Reciprocal protections and remedies

10.1 **Licensor representations.** For each grant, the Licensor must identify the Covered Materials and exclusions accurately, disclose known third-party restrictions that materially affect the grant, and represent only the ownership or licensing authority it can substantiate. No representation extends to excluded or unverified material.

10.2 **Licensee representations.** The Licensee must use the Covered Materials within the written scope, preserve required notices, maintain reasonably accurate covered-activity records, protect confidential information, and pay only amounts properly due under the executed Schedule A.

10.3 **Verification rights.** The Licensee may request reasonable evidence that the Licensor has authority to grant the specified rights and that the covered artifact manifest matches the grant. The Licensor may redact unrelated confidential information, but must provide enough evidence to substantiate the grant or exclude the disputed material. The Licensor may request records reasonably necessary to verify covered commercial calculations, subject to the limits in the governing license and Schedule A.

10.4 **Balanced audit safeguards.** Any audit must be performed by an independent professional bound by confidentiality, during reasonable business hours, on reasonable notice, and only to the extent necessary to verify the specific issue. Audits must not expose unrelated source code, customer identities, personal data, credentials, trade secrets, or other confidential information. The requesting party bears ordinary audit costs unless the governing agreement's stated material-underpayment rule or another expressly agreed, reciprocal cost rule applies.

10.5 **Notice and cure.** Except for urgent relief reasonably necessary to prevent imminent irreparable harm, a party alleging material breach must give written notice describing the breach and allow the cure period stated in the executed agreement. If no period is stated, the parties must use the applicable governing-license provision and mandatory law; this amendment does not invent a shorter period. A good-faith dispute over a calculation is not, by itself, proof of material breach.

10.6 **Proportionate remedies.** Remedies must be limited to the breach and rights actually granted. Suspension or termination must not be used to collect amounts that are not yet due, disputed in good faith, or outside the executed Schedule A. Accrued undisputed amounts, confidentiality, attribution, and lawful evidence-retention duties survive as specified by the governing agreement and applicable law.

10.7 **No waiver of mandatory rights.** Nothing in this amendment excludes liability or remedies that cannot lawfully be excluded, or limits rights that applicable law makes non-waivable.

## 11. Versioning, precedence, and execution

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
