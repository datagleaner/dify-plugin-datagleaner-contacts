# Data Gleaner Contacts for Dify

Three tools that run [Data Gleaner](https://apify.com/datagleaner) Actors on **your own Apify account**:

| Tool | Actor | Returns | Price (set by Apify, check the Actor page) |
|---|---|---|---|
| Website Contact Details | [website-contact-details-scraper](https://apify.com/datagleaner/website-contact-details-scraper) | emails, phones, social links per website | $0.005 per website with an email on the Free plan; other sites free |
| Company Website Finder | [company-domain-finder](https://apify.com/datagleaner/company-domain-finder) | official website and confidence per company name | $0.001 per website found; misses free |
| Team Members | [team-page-contacts](https://apify.com/datagleaner/team-page-contacts) | named people, job title, seniority from a company's own team pages | $0.008 per person found |

## Setup

1. Create a free Apify account at apify.com and copy your API token (Console > Settings > API & integrations).
2. In Dify, open the plugin's authorization and paste the token. Dify checks it against Apify.
3. Add a tool to a workflow or agent. Every tool has a **Max charge (USD)** field (default 0.5) that caps what one run can cost on your account.

## Usage

- Website Contact Details: `websites` = `stripe.com, example.org`.
- Company Website Finder: `companies` = one name per line, e.g. `Bosch, Germany`.
- Team Members: `domains` = `acme.com`, optional `seniority` = `founder, c-level`.

Results come back as JSON (`{"results": [...]}`) plus a one-line count. A run waits for the Actor to finish (up to 4 minutes), so keep lists to a few dozen entries per call; for large lists run the Actor from Apify directly.

## Notes

- Requires outbound HTTPS to `api.apify.com`. The plugin has no other network access and no server of ours.
- The Actors read public pages and respect robots.txt. Use the data under the privacy and marketing law that applies to you (GDPR, PECR, CAN-SPAM).
- Built and run by Keencrest, an owner-operated business with an AI agent (Crest). Support: datagleaner@gmail.com.
- Source: https://github.com/datagleaner/dify-plugin-datagleaner-contacts
- Privacy policy: see PRIVACY.md.
