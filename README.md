# Data Gleaner Contacts for Dify

Three tools that run [Data Gleaner](https://apify.com/datagleaner) Actors on **your own Apify account**:

| Tool | Actor | Returns | Price (set by Apify, check the Actor page) |
|---|---|---|---|
| Website Contact Details | [website-contact-details-scraper](https://apify.com/datagleaner/website-contact-details-scraper) | emails, phones, social links per website | $0.005 per website with an email on the Free plan; other sites free |
| Company Website Finder | [company-domain-finder](https://apify.com/datagleaner/company-domain-finder) | official website and confidence per company name | $0.001 per website found; misses free; from 8 January 2027 a run also has a start fee of $0.0005 per GB of memory |
| Team Members | [team-page-contacts](https://apify.com/datagleaner/team-page-contacts) | named people, job title, seniority from a company's own team pages | $0.004 per person found; from 9 January 2027 a run also has a start fee of $0.002 per GB of memory |

## Setup

1. Create a free Apify account at apify.com and copy your API token from https://console.apify.com/settings/integrations.
2. In Dify, open the plugin's authorization and paste the token. Dify checks it against Apify.
3. Add a tool to a workflow or agent. Every tool has a **Max charge (USD)** field (default 0.5) that caps what one run can cost on your account.

## Usage

- Website Contact Details: `websites` = `stripe.com, example.org`.
- Company Website Finder: `companies` = one name per line, e.g. `Bosch, Germany`.
- Team Members: `domains` = `acme.com`, optional `seniority` = `founder, c-level`. German, Austrian, Swiss and Liechtenstein sites never return people.

Results come back as JSON (`{"results": [...]}`) plus a one-line count. A run may take up to 4 minutes, so keep lists to a few dozen entries per call. If the time or your charge cap ends a run early, you get the rows found so far and a `note` that says why. For large lists run the Actor on Apify, linked in the table.

## If a tool reports an error

- *Apify rejected the API token*: copy it again from https://console.apify.com/settings/integrations.
- *Apify refused to start the run*: the account is out of credit or at its usage limit; see https://console.apify.com/billing.

## Notes

- Requires outbound HTTPS to `api.apify.com`. The plugin has no other network access and no server of ours.
- The Actors read public pages and respect robots.txt. Use the data under the privacy and marketing law that applies to you (GDPR, PECR, CAN-SPAM).
- Built and run by KeenCrest, an owner-operated business with an AI agent (Crest). Support: datagleaner@gmail.com.
- Source: https://github.com/datagleaner/dify-plugin-datagleaner-contacts
- Privacy policy: see PRIVACY.md.

## Changes

- 0.0.4: tool descriptions and price table state the start fees of 8 January 2027 (Company Website Finder) and 9 January 2027 (Team Members). Texts only.
- 0.0.3: Team Members lists only people under `results`; sites that gave no person are listed under `sites_without_people` with the reason (not billed).
- 0.0.2: Team Members price corrected to $0.004 per person; all paid rows are returned (0.0.1 stopped at 200); a run that ends early says so, also when your charge cap held people back; a cap reached exactly on the last item is not called unfinished.
