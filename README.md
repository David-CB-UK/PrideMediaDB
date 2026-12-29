# PrideMediaDB

> **TODO:** Add responsive mock-up here

*Responsive mock-up of the completed PrideMediaDB application, demonstrating its responsive design across desktop, tablet and mobile devices.*

[Live Site](TODO) | [GitHub Repository](https://github.com/David-CB-UK/PrideMediaDB/)

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [User Experience (UX)](#user-experience-ux)
   * [Project Purpose](#project-purpose)
   * [User Goals](#user-goals)
   * [User Goals and User Stories](#user-goals-and-user-stories)
   * [User Experience Goals](#user-experience-goals)
   * [Accessibility](#accessibility)
3. [Project Management](#project-management)
   * [Agile Development](#agile-development)
   * [GitHub Project Board](#github-project-board)
   * [Epics](#epics)
   * [User Stories and Acceptance Criteria](#user-stories-and-acceptance-criteria)
   * [MoSCoW Prioritisation](#moscow-prioritisation)
   * [Backlog Refinement](#backlog-refinement)
   * [Development Workflow](#development-workflow)
4. [Design](#design)
   * [Research and Design Inspiration](#research-and-design-inspiration)
   * [Visual Design](#visual-design)
   * [Colour Scheme](#colour-scheme)
   * [Typography](#typography)
   * [Logo and Branding](#logo-and-branding)
   * [Favicon & App Icons](#favicon--app-icons)
   * [Wireframes](#wireframes)
5. [Features](#features)
   * [Planned Features](#planned-features)
   * [Implemented Features](#implemented-features)
   * [Responsive Design](#responsive-design)
   * [User Authentication](#user-authentication)
   * [Film Discovery and Search](#film-discovery-and-search)
   * [Film Details and Representation](#film-details-and-representation)
   * [Ratings, Reviews and Watchlists](#ratings-reviews-and-watchlists)
6. [Database](#database)
   * [Database Design](#database-design)
      * [Migration History Reset During Development](#migration-history-reset-during-development)
   * [Database Design Diagrams](#database-design-diagrams)
   * [Populating the Representation Database](#populating-the-representation-database)
   * [Proposed Django Models](#proposed-django-models)
7. [API Integration](#api-integration)
   * [API Research](#api-research)
   * [TMDb Integration](#tmdb-integration)
   * [API Feedback and Error Handling](#api-feedback-and-error-handling)
8. [Technologies Used](#technologies-used)
   * [Languages](#languages)
   * [Frameworks and Libraries](#frameworks-and-libraries)
   * [Database Technology](#database-technology)
   * [Development and Version Control](#development-and-version-control)
9. [Security and Credential Management](#security-and-credential-management)
10. [Testing](#testing)
11. [Deployment](#deployment)
12. [Project Structure](#project-structure)
13. [Credits](#credits)
14. [References](#references)
15. [Acknowledgements](#acknowledgements)
16. [Future Development](#future-development)
17. [Reflections](#reflections)

---

## Project Overview

[Back to top](#pridemediadb)

---

## User Experience (UX)

[Back to top](#pridemediadb)

---

### Project Purpose

PrideMediaDB is being developed to provide a dedicated resource for discovering and exploring LGBTQ+ films and understanding the representation and context within them.

While existing film databases provide extensive general information about films, information relating specifically to LGBTQ+ representation, themes and context can be more difficult to find and is often spread across multiple sources. Research carried out during the planning of this project also identified gaps, duplicates, inconsistent categorisation and information requiring further verification within existing LGBTQ+ film resources.

PrideMediaDB aims to address this by providing a focused, structured database of LGBTQ+ film information, allowing users to discover films and explore information such as LGBTQ+ representation, themes, age ratings and other relevant details. External services can be used to complement this information rather than being recreated within the project.

Users will also be able to keep track of films they are interested in or have watched, rate and review films, contribute film suggestions, and share film information or their reviews with others who may be interested.

The project is designed to provide an accessible, responsive and engaging experience across desktop, tablet and mobile devices, with additional features and enhancements planned for future development.

[Back to top](#pridemediadb)

---

### User Goals

PrideMediaDB is designed around the following user goals:

- **Discover films** — Browse, search and filter the database to find LGBTQ+ films that match their interests.
- **Browse curated collections** — Explore curated groups of LGBTQ+ films organised around shared themes, subjects, formats or other areas of interest.
- **Explore films and representation** — View detailed film information and explore LGBTQ+ representation, themes, categories, age ratings and other relevant information.
- **Explore additional film information** — Access relevant metadata and links to trusted external film information and ratings, including information provided through integrated external services.
- **Keep track of films** — Add films to a personal Watchlist and mark films as watched.
- **Rate and review films** — Create, view, edit and delete personal ratings and reviews to record and share opinions about films.
- **Contribute to the database** — Suggest films that may be missing from PrideMediaDB for consideration and approval.
- **Share film information** — Share individual film pages with others through social media or messaging services.
- **Use the application easily and accessibly** — Navigate and use PrideMediaDB effectively across desktop, tablet and mobile devices, including users with different accessibility needs.

These goals provide the foundation for the user stories and acceptance criteria used to plan and develop the project.

[Back to top](#pridemediadb)

---

### User Goals and User Stories

The user goals identified for PrideMediaDB are translated into user stories that describe what users need to accomplish and why. These stories provide the basis for the acceptance criteria used during development.

| User Goal | User Stories |
|---|---|
| **Discover films** | As a visitor, I want to browse and search the film database so that I can discover LGBTQ+ films that interest me. |
| **Browse curated collections** | As a visitor, I want to browse curated collections of LGBTQ+ films so that I can discover films grouped by shared themes, subjects, formats or other areas of interest. |
| **Explore films and representation** | As a visitor, I want to view detailed film information and LGBTQ+ representation so that I can understand what a film is about and how LGBTQ+ representation is presented. |
| **Explore additional film information** | As a visitor, I want to access relevant film metadata, external information and ratings so that I can explore information from additional trusted sources. |
| **Keep track of films** | As a registered user, I want to add films to my Watchlist and mark films as watched so that I can keep track of films I want to see and have already watched. |
| **Rate and review films** | As a registered user, I want to create, edit and delete my ratings and reviews so that I can record and share my opinions about films. |
| **Contribute to the database** | As a registered user, I want to suggest films that are missing from the database so that they can be considered for inclusion. |
| **Manage film suggestions** | As an administrator, I want to review and approve or reject suggested films so that only appropriate and relevant films are added to the database. |
| **Manage film data** | As an administrator, I want to add, edit and manage film information so that the database remains accurate and up to date. |
| **Share film information** | As a visitor, I want to share an individual film page so that I can recommend or discuss a film with others. |
| **Use the application easily and accessibly** | As a user, I want the application to be responsive, accessible and easy to navigate so that I can use it effectively across different devices and accessibility needs. |

The user stories are managed through the project's GitHub Issues and Project Board; [GitHub Issues](https://github.com/David-CB-UK/PrideMediaDB/issues). Acceptance criteria are used to define when each story has been completed.

[Back to top](#pridemediadb)

---

### User Experience Goals

[Back to top](#pridemediadb)

---

### Accessibility

[Back to top](#pridemediadb)

---

## Project Management

PrideMediaDB is developed using Agile principles, with GitHub Issues and GitHub Projects used to organise, prioritise and track development work.

[Back to top](#pridemediadb)

---

### Agile Development

[Back to top](#pridemediadb)

---

### GitHub Project Board

The [PrideMediaDB – GitHub Project Board](https://github.com/users/David-CB-UK/projects/6/views/2) is used to manage user stories, development tasks and progress throughout the project.

[Back to top](#pridemediadb)

---

### Epics

[Back to top](#pridemediadb)

---

### User Stories and Acceptance Criteria

[Back to top](#pridemediadb)

---

### MoSCoW Prioritisation

The project uses the MoSCoW method to prioritise requirements according to their importance and available development time.

The current planning baseline allocates development effort as follows:

- **Must Have (60%)** – Essential requirements for the project.
- **Should Have (20%)** – Important features that add value but are not essential.
- **Could Have (20%)** – Desirable features to implement if time allows.
- **Won't Have** – Features excluded from the current assessed project scope and reserved for potential future development.

_Note:_ Features classified as Won't Have are recorded separately in the GitHub Project Board's Won't Do column to make the agreed exclusions clear and distinguish them from active development work.

For the complete prioritised requirements and user stories, see the [Project Backlog](docs/project-backlog.md).

[Back to top](#pridemediadb)

---

### Backlog Refinement

[Back to top](#pridemediadb)

---

### Development Workflow

[Back to top](#pridemediadb)

---

## Design

[Back to top](#pridemediadb)

---

### Research and Design Inspiration

[Back to top](#pridemediadb)

---

### Visual Design

[Back to top](#pridemediadb)

---

### Colour Scheme

The PrideMediaDB colour scheme is designed around a modern, cinematic interface for discovering and exploring LGBTQ+ film and media. The primary visual direction uses deep navy and blue-grey tones to create a strong dark interface, with a corresponding light theme using the same visual relationships and a neutral light background.

The **dark theme is the primary visual direction**, as it provides strong contrast with film imagery and allows the colourful PrideMediaDB branding to stand out. A light theme is also planned as a companion option to support **accessibility and user preference**. Providing a choice of theme allows users to select the viewing experience they find most comfortable, while both themes will maintain appropriate colour contrast and readability.

A limited core palette was selected to keep the interface visually consistent and avoid excessive use of colour. The two themes were developed using **[Coolors](https://coolors.co/)** and will be reviewed during implementation and accessibility testing.

#### Dark Theme

<details>
<summary><strong>Dark Theme Colour Palette</strong> (Click to expand)</summary>

![Dark theme colour palette](assets/images/readme-images/dark-coolors.png)

*Colour palette created using Coolors, illustrating the primary colours used throughout the PrideMediaDB dark theme.*

</details>

The dark theme uses deep navy and blue-grey tones as its foundation, with a warm yellow accent used for primary actions, ratings and selected interface highlights.

#### Light Theme

<details>
<summary><strong>Light Theme Colour Palette</strong> (Click to expand)</summary>

![Light theme colour palette](assets/images/readme-images/light-coolors.png)

*Colour palette created using Coolors, illustrating the primary colours used throughout the PrideMediaDB light theme.*

</details>

The light theme uses lighter neutral surfaces and dark navy text while retaining the same visual identity as the dark theme. It is intended as a companion theme rather than a separate colour scheme.

#### PrideMediaDB Rainbow Gradient

The PrideMediaDB rainbow gradient is a separate **brand treatment** rather than part of the core colour palette. It provides the distinctive rainbow identity of the project while allowing the main interface to remain visually controlled.

<details>
<summary><strong>Rainbow Gradient Examples</strong> (Click to expand)</summary>

![PrideMediaDB rainbow gradient examples](assets/images/readme-images/rainbow-gradient-examples.png)

*Examples of the PrideMediaDB rainbow gradient applied to selected interface elements, including buttons, progress and rating bars, navigation highlights, badges and accent lines.*

</details><br>

The gradient will be implemented using CSS and reused consistently across selected elements, including the logo, progress and rating bars, and other visual highlights. The final gradient will use smooth transitions between rich rainbow tones rather than treating each colour as a separate block. Representation labels will use colours associated with their relevant Pride flags where appropriate, rather than using the general PrideMediaDB gradient for every category.

[Back to top](#pridemediadb)

---
### Typography

[Back to top](#pridemediadb)

---

### Logo and Branding

PrideMediaDB uses a distinctive rainbow-gradient wordmark to reflect the project's focus on LGBTQ+ film and media while maintaining a professional and contemporary visual identity.

The logo combines the PRIDEMEDIADB wordmark with the tagline "Find it. Watch it. Celebrate it." The gradient moves through a range of warm and cool rainbow tones, creating a consistent visual connection with the project's wider colour scheme.

The visual identity was developed from my own design ideas and refined through an iterative process using ChatGPT. ChatGPT was used to explore and develop visual concepts from my prompts and design requirements, with the final design decisions, colour choices and overall branding selected and reviewed by me.

The logo uses a transparent background to allow flexible placement within the application. Both light and dark backgrounds were considered during the design process; however, the logo has the strongest visual impact against a dark or black background, where the rainbow gradient and white tagline provide greater contrast and visual emphasis. The final interface will therefore use the logo primarily within the dark visual theme, while ensuring branding remains recognisable across the wider design system.

The logo has been provided in WebP format to reduce file size while maintaining visual quality and supporting website performance.

<details>
<summary><strong>PrideMediaDB Logo</strong> (Click to expand)</summary>

### Dark background

![PrideMediaDB logo on dark background](assets/images/pridemediadb-logo-dark.png)

### Light background

![PrideMediaDB logo on light background](assets/images/pridemediadb-logo-light.png)

</details>

[Back to top](#pridemediadb)

---

#### Favicon & App Icons

The PrideMediaDB favicon and app icon uses a ring and play symbol as a simple and recognisable extension of the main brand identity. The rainbow treatment connects the icon to the wider PrideMediaDB visual design, while the simplified form allows it to remain clear at small sizes.

Multiple icon formats and sizes are used to support consistent branding across desktop browsers, search results and mobile devices.

<details>
<summary><strong>Browser Favicon</strong> (Click to expand)</summary>

![PrideMediaDB browser favicon examples](assets/images/readme-images/browser-favicon.png)

*PrideMediaDB favicon shown in browser tabs and Google search results in both light and dark themes.*

</details><br>

<details>
<summary><strong>Android App Icons</strong> (Click to expand)</summary>

![PrideMediaDB Android icon examples](assets/images/readme-images/android-icons.png)

*PrideMediaDB icon shown in Android home-screen, splash-screen and app-switcher contexts.*

</details><br>

<details>
<summary><strong>iOS App Icon</strong> (Click to expand)</summary>

![PrideMediaDB iOS app icon](assets/images/readme-images/ios-icon.png)

*PrideMediaDB icon shown as an iOS home-screen app icon.*

</details><br>

**UX Rationale:**  
Using a consistent favicon and app icon across browsers and mobile devices helps users recognise PrideMediaDB quickly when browsing, switching between applications, bookmarking the site or adding it to a device home screen. The icon also maintains the visual connection between the main PrideMediaDB wordmark and the wider film/media branding.

[Back to top](#pridemediadb)

---

### Wireframes

This section documents the planning and design of the PrideMediaDB user interface, from initial wireframes to more detailed visual mock-ups.

ChatGPT was used as a design aid to explore layouts, generate visual concepts and develop alternative approaches. Unlike my previous projects, in this project, I wanted to explore how AI-assisted design could help me develop ideas, compare different layouts and produce visual examples before implementation and in doing so possibly speed up the initial design process.

The results varied, and some designs required repeated revisions to get closer to what I wanted. Even after several attempts, some details did not turn out as intended, but the designs could still provide useful examples and ideas to work from.

Design decisions remained guided by the project's requirements and my own preferences. This included selecting useful layouts and features, rejecting unsuitable alternatives, refining the colour schemes and branding, and considering how the interface should work for different users. The aim was not to accept every generated design as a finished product, but to use the most useful elements as a basis for further planning and development.

The wireframes are being reviewed and organised by page and feature. Low-fidelity wireframes will help establish page structure and functionality, while selected high-fidelity mock-ups will provide more detailed visual references. Not every page requires a high-fidelity design, and logged-in and logged-out versions are included where the user experience differs.

The designs will be refined as necessary to maintain consistency with the agreed branding, user stories, acceptance criteria, accessibility considerations and responsive layout requirements. The wireframes support the planning process; implementation and functionality will be developed and tested separately in accordance with the project's Test-Driven Development (TDD) requirements.

**Wireframes and delivery scope**

The wireframes illustrate the proposed user experience and may include features that are not planned for implementation during the current Project 3 delivery period. Final implementation scope will be determined by the MoSCoW prioritisation of user stories and requirements, taking account of the project assessment criteria, available development time and technical feasibility.

Features marked as *Could Have* may be deferred if time or technical constraints prevent implementation. Features explicitly excluded from the current release will be documented as *Won't Have* for this delivery period, without necessarily ruling them out as future enhancements.

<details>
<summary><strong>1. Homepage</strong> (Click to expand)</summary>

#### Logged-out homepage — Low resolution

![Logged-out homepage wireframe](assets/images/readme-images/wireframes/homepage-logged-out-low-res.png)

This wireframe shows the main homepage layout for visitors who are not signed in.

#### Logged-in homepage — Low resolution

![Logged-in homepage wireframe](assets/images/readme-images/wireframes/homepage-logged-in-low-res.png)

This wireframe will show the homepage available to signed-in users.

#### Logged-out homepage — High resolution Dark

![Logged-out homepage — Dark theme](assets/images/readme-images/wireframes/hompage-logged-out-dark-logged-out.png)

This design develops the logged-out low res homepage into a more detailed visual mock-up using the dark theme.

#### Logged-out homepage — High resolution Light

![Logged-out homepage — Light theme](assets/images/readme-images/wireframes/hompage-logged-out-light-logged-out-high-red.png)

This design provides a light-theme version of the logged-out homepage.
</details>

<details>
<summary><strong>2. Browse Films and Search Results</strong> (Click to expand)</summary>

#### Browse films / Search results Page

![Browse films wireframe](assets/images/readme-images/wireframes/browse-films-logged-out-low-res.png)

This wireframe shows how users browse the film database and explore available titles.

#### Search and results

![Search and results wireframe](assets/images/readme-images/wireframes/search-and-results.png)

This wireframe shows the search interface and how matching films are displayed.

</details>

<details>
<summary><strong>3. Film Detail Page</strong> (Click to expand)</summary>

#### Logged in and out film details Page

![Film detail page wireframe](assets/images/readme-images/wireframes/title-detail-low-res.png)

This wireframe shows the individual film detail page for both signed-in and signed-out visitors. It brings together key film information, LGBTQ+ representation details, community ratings and reviews, and actions available to users depending on whether they are logged in. Signed-in users can manage their own rating and review and use personal film-tracking features, while visitors can explore film information and are prompted to sign in when accessing member-only actions.

_**Note:** Where to Watch is shown as a potential future enhancement and is not planned for implementation in the current Project 3 release._

</details>

<details>
<summary><strong>4. My Account and User Dashboard</strong> (Click to expand)</summary>

#### User dashboard

![User dashboard wireframe](assets/images/readme-images/wireframes/my-account-and-user-dashboard.png)

This wireframe explores the account dashboard available to signed-in users.

</details>

<details>
<summary><strong>5. Registration and Login</strong> (Click to expand)</summary>

#### Login and Registration

![Login wireframe](assets/images/readme-images/wireframes/login-and-registration-mockups.png)

![Login wireframe](assets/images/readme-images/wireframes/login-and-registration-low-res.png)

This page will allow existing users to sign in or click through to the  Registration page which will allow new users to create an account.

</details>

<details>
<summary><strong>6. Watchlist and Watched Films</strong> (Click to expand)</summary>

![Watchlist and watched films wireframe](assets/images/readme-images/wireframes/watchlist-and-watched-low-res.png)

This page allows signed-in users to view their Watchlist and Watched films. Marking a film as watched removes it from the Watchlist and records when it was marked as watched.

</details>

<details>
<summary><strong>7. Ratings and Reviews</strong> (Click to expand)</summary>

#### My ratings and reviews

![My ratings and reviews wireframe](assets/images/readme-images/wireframes/my-ratings.png)

This wireframe tab shows the ratings and reviews submitted by a signed-in user, with each film displayed alongside the user's 1–5 star rating and any optional written review. Ratings can be submitted without a written review. Users can view their previous ratings and reviews in one place, with each film linking to its individual film detail page, where they can manage their own rating or review.

</details>

<details>
<summary><strong>8. Suggest a Film</strong> (Click to expand)</summary>

![Suggest a film wireframe](assets/images/readme-images/wireframes/film-suggestion.png)

This page will allow signed-in users to suggest a film for inclusion in the database.

</details>

<details>
<summary><strong>9. Film Management</strong> (Click to expand)</summary>
<br>
Film records will be managed through Django's built-in administration interface, where it meets the project's requirements. This will allow authorised administrators to add, view, update and manage film information without requiring a separate custom management interface.

The implementation will be tested to ensure that film records can be managed correctly and that administrative access is restricted to authorised users.

A custom film management interface is not currently planned for Project 3.

</details>

<details>
<summary><strong>10. Film Suggestion Review</strong> (Click to expand)</summary>
<br>
Submitted film suggestions will be reviewed through Django's built-in administration interface, where it meets the project's requirements. This will allow authorised administrators to review suggestions and approve or reject them before films are added to the PrideMediaDB catalogue.

The implementation will be tested to ensure that suggestions can be reviewed and their status managed correctly, and that administrative access is restricted to authorised users.

A separate custom film suggestion review interface is not currently planned for Project 3.

</details>

<details>
<summary><strong>11. Custom 404 Error Page</strong> (Click to expand)</summary>

![404 error page light wireframe](assets/images/readme-images/wireframes/404-light-high-res.png)

![404 error page dark wireframe](assets/images/readme-images/wireframes/404-dark-high-res.png)

These pages will help users recover when they visit a page that cannot be found.

</details>

<br>

[Back to top](#pridemediadb)

---

## Features

[Back to top](#pridemediadb)

---

### Planned Features

[Back to top](#pridemediadb)

---

### Implemented Features

[Back to top](#pridemediadb)

---

### Responsive Design

PrideMediaDB is developed using a **mobile-first approach**, with layouts designed initially for smaller screens and progressively adapted for tablets, laptops and desktop computers. The site will be responsive, allowing its content and navigation to adjust to different screen sizes and devices.

The design will aim to provide a consistent experience across screen sizes, with consideration for readable text, accessible controls, clear navigation and layouts that make effective use of the available space. Both dark and light themes will be supported across the site.

Responsive behaviour will be implemented and tested as the relevant pages and features are developed.


[Back to top](#pridemediadb)

---

### User Authentication

[Back to top](#pridemediadb)

---

### Film Discovery and Search

[Back to top](#pridemediadb)

---

### Film Details and Representation

[Back to top](#pridemediadb)

---

### Ratings, Reviews and Watchlists

[Back to top](#pridemediadb)

---

## Database

[Back to top](#pridemediadb)

---

### Database Design

Database design began during the planning stage to identify the information PrideMediaDB needs to store and how different records relate to one another.

[ERD Plus](https://erdplus.com/) was used to explore the proposed entities, attributes and relationships and create two initial database-design diagrams:

- **Conceptual Entity Relationship Diagram (ERD):** illustrates the proposed entities, their attributes and relationships.
- **Relational Schema:** translates the conceptual design into database tables, including primary keys, foreign keys and relationships between tables. This schema was generated using ERDPlus from the conceptual design.

The initial design considers the project's main data requirements, including films, users, ratings, reviews, watchlists, watched status, film suggestions and LGBTQ+ representation.

These diagrams document the planning-stage design rather than a confirmed final database structure. The generated relational schema will be reviewed against the project's user stories, acceptance criteria and prioritised features as development progresses.

Following an Agile approach, the design may evolve as requirements are refined and implementation decisions are made. Test Driven Development (TDD) will guide implementation and help verify expected behaviour, including relevant model relationships, validation rules and data constraints.

Django models and migrations will be used to implement and manage the database structure. Depending on the relationships involved, Django may generate intermediary tables automatically or use explicitly defined models where additional fields or constraints are required.

The Django Models section will document the database structure actually implemented. The initial diagrams are retained as evidence of the design process and should not be interpreted as a guarantee that every proposed table or relationship will be included in the finished application.

### Migration History Reset During Development

During the development of PrideMediaDB, I reviewed how the Django applications and models were organised. I decided that the Representation model would be better placed in its own representations application rather than within the films application. This provides a clearer separation between the film catalogue and the representation categories associated with films, and gives the project a more organised structure as it develops.

As this change affected the application structure and the relationships between the models, I also needed to update the database migrations. Since the database only contained development and test data, I decided that resetting the existing migration history and creating new initial migrations would be a simpler approach than modifying the previous migrations.

Before doing this, I created a backup of the database so that I could restore its previous state if necessary. I then removed the previous application migrations, generated new initial migrations to reflect the updated model structure, and successfully applied them to the development database.

[Back to top](#pridemediadb)

---

### Database Design Diagrams

The following diagrams illustrate the initial database-design process undertaken using ERDPlus.

<details>
<summary><strong>Conceptual Entity Relationship Diagram</strong> (Click to expand)</summary>

![PrideMediaDB conceptual entity relationship diagram created using ERDPlus](assets/images/readme-images/conceptual-erd.png)

*Conceptual design showing the proposed entities, their attributes and relationships.*

</details><br>

<details>
<summary><strong>Initial Relational Schema</strong> (Click to expand)</summary>

![PrideMediaDB initial relational schema generated using ERDPlus](assets/images/readme-images/relational-schema.png)

*Initial relational schema generated from the conceptual design, showing proposed tables, primary keys and foreign keys. The generated structure remains subject to review.*

</details><br>

[Back to top](#pridemediadb)

---

### Populating the Representation Database

The Representation model required a fairly large amount of initial data, including different identities, categories, definitions, alternative names and associated pride flag references. Adding each record individually through the Django Admin interface would have been time-consuming.

I therefore explored a quicker way of adding the initial data using Django fixtures and the `loaddata` management command. With substantial guidance from ChatGPT (OpenAI), I identified this as a suitable approach for importing the initial dataset directly into the database using a JSON file.

This also provides a practical starting point for maintaining the data. The initial records can be imported in bulk, while individual representations can still be added, edited or updated later through the Django Admin interface if the catalogue needs to expand or change.

This allowed me to consider both the initial development workload and how the data could be maintained as the project develops.

### Kometa Catalogue Importer

The Kometa Catalogue Importer was developed to populate and maintain the film catalogue using my own existing [Kometa](https://kometa.wiki/en/latest/) master YAML file (`Movies-LGBT.yml`). Rather than manually entering thousands of film records and collection memberships, I developed a custom Django management command to process the source catalogue and import its supported information into PostgreSQL.

This part of the project received substantial technical support from ChatGPT (OpenAI), which assisted throughout the design, implementation, troubleshooting, testing and refinement of the importer.

The development involved working with Django models and its Object-Relational Mapper (ORM), YAML processing, database transactions, data validation, source identification and automated testing using a Test-Driven Development (TDD) approach.

The importer supports:
- Creating new Film records using IMDb identifiers and reusing existing records without overwriting manually curated information.
- Creating and maintaining Collections and their associated Kometa configuration.
- Recording individual source appearances, including repeated appearances.
- Retaining supported non-IMDb builder references as unresolved records rather than discarding them.
- Tracking import runs and identifying changes between versions of the source YAML.
- Flagging removed collection memberships for review rather than automatically deleting them.

The importer defaults to a dry-run operation, allowing the proposed changes to be reviewed before they are applied to the database. The original Kometa YAML remains unchanged.

**Running the importer**

From the project directory, with the virtual environment activated:

```bash
python3 manage.py import_kometa ./data/kometa/Movies-LGBT.yml
```

To apply the import to the database:

```bash
python3 manage.py import_kometa ./data/kometa/Movies-LGBT.yml --apply
```

The importer uses a SHA-256 checksum to identify the source file version and avoid repeating an identical consecutive import. Updated versions can be imported while retaining the history of previous import runs.

This development provided an opportunity to explore a more substantial backend process involving data extraction, validation, database relationships, transaction management, reconciliation and automated testing.

I retained responsibility for development decisions, implementation, running tests and verifying the resulting database records, with ChatGPT providing substantial technical and learning support throughout the process.


[Back to top](#pridemediadb)

---

### Proposed Django Models

Django models will define the data stored by PrideMediaDB and the relationships between records in the database.

Based on the current project requirements, the proposed data models are expected to cover the following areas:

- **Films:** Store the core film information required for browsing, searching and viewing film details.
- **Ratings and reviews:** Store users' ratings and written reviews separately, linked to the relevant film and user.
- **Watchlist and watched status:** Record films users want to watch and films they have watched, associated with their accounts.
- **Film suggestions:** Store user-submitted film suggestions and their moderation status for administrator review.
- **Genres and representation categories:** Organise films using reusable categories to support browsing and exploration of LGBTQ+ representation.
- **Additional film metadata:** Support relevant information such as release dates, languages, countries, age ratings and external film identifiers where required by the agreed features.

Django's built-in authentication system will be considered when implementing user accounts. Relationships between models will be defined according to the data requirements, using foreign keys, many-to-many relationships and intermediary models where appropriate.

The proposed models will be refined during development to reflect the prioritised user stories, acceptance criteria and testing requirements. The initial ERD and relational schema provide a starting point rather than a fixed specification for every model or database table.

Django migrations will be used to apply model changes to the database. The actual model structure and relationships will be documented as implementation progresses.

[Back to top](#pridemediadb)

---

## API Integration

[Back to top](#pridemediadb)

---

### API Research

[Back to top](#pridemediadb)

---

### TMDb Integration

[Back to top](#tmdb-integration)

---

### API Feedback and Error Handling

[Back to top](#pridemediadb)

---

### Technologies Used

The following technologies, frameworks, APIs _*(TODO:)*_ and development tools have been used during the development of PrideMediaDB. They support the development of the application, database design, version control and visual presentation of the website.

| Technology | Purpose |
|------------|---------|
| **[Coolors](https://coolors.co/)** | Used to document the project's colour palette during the design process. |
| **[Git](https://git-scm.com/)** | Version control throughout development. |
| **[GitHub](https://github.com/)** | Repository hosting and version control. |
| **[Visual Studio Code](https://code.visualstudio.com/)** | Primary development environment. |
| **[RealFaviconGenerator](https://realfavicongenerator.net/)** | Used to generate the favicon package and platform-specific icons from the completed project logo. |
| **[ChatGPT](https://chatgpt.com)** | Utilized as an AI-assisted learning and development tool to discuss implementation approaches, troubleshoot issues, and generate or refine project assets and documentation. (***TODO:** Expand as additional use cases arise)* |
| **[Google Gemini](https://gemini.google.com)** | Utilized for AI-assisted learning and development, as well as generating custom LGBTQ+ representation flag icons from tailored prompts. *(**TODO:** Expand as additional use cases arise)* |
| **[ERD Plus](https://erdplus.com/)** | As noted in [Database Design](#database-design) section; it was used to create two initial database-design diagrams and explore the proposed entities, attributes and relationships. |
| **[Pixelcut](https://www.pixelcut.ai/)** | Used to remove the background and create transparent edges for the logo image. |
| **[ImgBot](https://imgbot.net/)** | Automated image optimisation to reduce image file sizes and improve website loading performance -_free for open source projects_. |
| ~~**[PyYAML](https://pyyaml.org)**~~ | Initially used by the Kometa importer to parse and process my personal [Kometa](https://kometa.wiki/en/latest/) YAML configuration and metadata files. It was subsequently replaced by ruamel.yaml because its standard loading process does not preserve inline comments, which are needed to extract film-level annotations from the source catalogue. |
| **[ruamel.yaml](https://pypi.org/project/ruamel.yaml/0.19.1/)**| Used to read YAML files while preserving inline comments, formatting and key ordering. It supports extracting film-level annotations from the [Kometa](https://kometa.wiki/en/latest/) catalogue, which PyYAML's standard loading process discards. |


<!-- **TODO:**
| **Lighthouse** | Used through Chrome DevTools to assess performance, accessibility, best practices and SEO throughout development. |
| **[W3C HTML Validator](https://validator.w3.org/)** | Used to validate the project's HTML for syntax errors and standards compliance. |
| **[W3C CSS Validator](https://jigsaw.w3.org/css-validator/)** | Used to validate the project's CSS and identify potential issues. |
| **[JSHint](https://jshint.com/)** | Used to analyse the JavaScript code for syntax errors, potential bugs and code quality improvements. |
| **[JavaScript](https://developer.mozilla.org/docs/Web/JavaScript)** | Implements the game logic, DOM manipulation, score tracking and API interaction. |
| **[Bootstrap 5](https://getbootstrap.com/)** | Used for the responsive grid system, navigation bar, accordion component and utility classes. |
| **[Fetch API](https://TBC)** | **TODO:**
| **[Google Fonts](https://fonts.google.com/)** | Provides the **TODO:**TO ADD  and **TODO:**TO ADD  typefaces used throughout the application. |
| **[GitHub Pages](https://pages.github.com/)** | Hosts the live application. |
| **[Image Robo](https://imagerobo.com/)** | Used to resize the custom card back image to match the Deck of Cards API dimensions (226 × 314 pixels). |
| **[Chrome DevTools](https://developer.chrome.com/docs/devtools/)** | Used for debugging, responsive testing and Lighthouse analysis. |
| **[PhotoRoom](https://www.photoroom.com/)** | Used to remove the background and create transparent edges for the custom card back image. |
| **[WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/)** | Used to verify colour contrast ratios and support accessibility testing. |
| **[Am I Responsive?](https://ui.dev/amiresponsive)** | Used to generate the responsive device mock-up image displayed within the project documentation. |
-->

<br>

[Back to top](#pridemediadb)

---

### Languages

| Technology | Purpose                                                  |
| ---------- | ------- |
| **[Python](https://www.python.org/)** | Main programming language used for backend development.  |
| **[HTML5](https://developer.mozilla.org/docs/Web/HTML)** | Provides the semantic structure of the application. |
| **[CSS3](https://developer.mozilla.org/docs/Web/CSS)** | Creates the custom styling, responsive layout and animations. |
| JavaScript | Provides client-side interactive functionality. |

<br>

[Back to top](#pridemediadb)

---

### Frameworks and Libraries

| Framework  | Purpose                                                  |
| ---------- | -------------------------------------------------------- |
 **[Django 5.2](https://www.djangoproject.com/)** | Python web framework used to build the application.  |
| **[Bootstrap](https://getbootstrap.com/)**  | Supports responsive layouts and interface components.    |

<br>

[Back to top](#pridemediadb)

---

### Database Technology

| Technology | Purpose                                                  |
| ---------- | -------------------------------------------------------- |
| **PostgreSQL** | Relational database used to store application data.      |

<br>

[Back to top](#pridemediadb)

---

### Development and Version Control

[Back to top](#pridemediadb)

---

## Security and Credential Management

This section documents the approach taken to managing application credentials and environment-specific configuration during development, including a security incident identified during development across multiple computers and the subsequent remediation.

### Security Incident — 29 December 2026

#### Discovery

During development, I maintain separate working environments on my MacBook Pro and iMac, allowing me to work flexibly and continue development when away from my main computer.

After updating the iMac from GitHub with changes pushed from the MacBook Pro, I noticed that the `env.py` file had also been copied across.

This prompted me to investigate why the file was present on both computers and whether it was being tracked by Git.

The investigation identified that `env.py` had previously been committed to the PrideMediaDB Git repository and pushed to GitHub. Although the file was excluded from my intended environment-specific configuration, it had been included in the repository's historical commits.

The file contained sensitive configuration values, including:

- Django `SECRET_KEY`
- TMDb API Read Access Token
- Cloudinary connection credentials (`CLOUDINARY_URL`)
- PostgreSQL database connection credentials (`DATABASE_URL`)

#### Root Cause

The issue was caused by an incomplete `.gitignore` configuration.

The problem was that my existing ignore rules in `.gitignore` already excluded `.env`, `.env.py` and `.env.*`, but did not explicitly include `env.py`, which was the actual filename being used, because the filename did not match any of those rules, Git continued to track it and include it in the repository.

Consequently, Git continued tracking the file. Adding an ignore rule alone would not have removed a file that was already tracked or its contents from previous commits.

#### Immediate Remediation

The following changes were made with the help of [ChatGPT](https://chatgpt.com):

1. Updated `.gitignore` to explicitly exclude `env.py`.
2. Removed `env.py` from Git tracking while retaining the local file on both computers.
3. Removed the `import env` statement from `config/settings.py`.
4. Confirmed that Django settings load environment variables from the local `.env` file, with production configuration supplied through Heroku Config Vars.
5. Generated a replacement Django secret key and updated the relevant environments.
6. Regenerated the TMDb API Read Access Token and updated both local environments and Heroku.
7. Created a separate Cloudinary service-user credential and updated the local environments and Heroku.

#### Git History Rewrite

Removing `env.py` from the latest version of the repository did not remove it from earlier commits. A history rewrite was therefore required.

I installed `git-filter-repo` and used the following command on both computers:

```bash
git filter-repo --force --path env.py --invert-paths
```

Before rewriting the history, I created separate Git bundle backups on the MacBook Pro and iMac.

The rewritten history was then force-pushed from the MacBook Pro to GitHub, replacing the previous `main` branch history. The repository and its project files were retained.

The updated `main` branch points to commit:

`f5e182a` — Remove environment secrets from version control

The iMac was subsequently synchronised with the rewritten GitHub history, ensuring both development environments used the same cleaned commit history.

#### Verification

The following checks were completed:

- Confirmed that `git log --all --oneline -- env.py` returned no results on both computers.
- Confirmed that the local `env.py` files remained available.
- Confirmed that `.gitignore` correctly excludes `env.py`.
- Confirmed that both computers and GitHub's `main` branch use the rewritten history.
- Checked the additional published GitHub branches and fetched pull request 41. No reachable `env.py` history was found in the checked references.
- Confirmed that the Django test suite had previously passed on both development environments, with 196 tests passing on each.

#### Outstanding Security Considerations

The history rewrite removes the identified `env.py` file from the checked Git history. However, this does not establish that every possible credential has been removed from every historical file or external copy of the repository.

A wider repository-wide secret scan remains necessary to check for credentials that may have been committed elsewhere.

I also created backup copies of the repository before cleaning up its Git history. These backups still contain the old `env.py` file, so I have kept them locally and will not upload or share them.

#### Lessons Learned

This incident highlighted the importance of:

- Correctly configuring `.gitignore` before committing environment-specific files.
- Checking which files are tracked by Git rather than relying solely on ignore rules.
- Keeping credentials separate from application source code.
- Rotating credentials when exposure is identified.
- Understanding that removing a file from the latest commit does not remove it from Git history.
- Verifying the results of a history rewrite across repository branches and other references.

The project now uses environment-based configuration without importing the previous `env.py` module. The identified file has been removed from the rewritten Git history, and replacement credentials have been configured for the relevant development and production environments.

[Back to top](#pridemediadb)

---

## Testing

Details of the project's testing strategy, including automated testing and TDD, are documented in the separate Testing document.

[View Testing Documentation](docs/testing.md)

[Back to top](#pridemediadb)

---

## Deployment

[Back to top](#pridemediadb)

---

## Project Structure

[Back to top](#pridemediadb)

---

## Credits

[Back to top](#pridemediadb)

---

## References

Other References and Supporting Resources Used During Development:

**_Books_**
- Melé, A. (2024) Django 5 by example: Build powerful and reliable Python web applications from scratch. 5th edn. Birmingham: Packt Publishing.

**_Online Images_**

- British Board of Film Classification (2019) [*BBFC PG 2019*](classifications/images/classification-symbols/BBFC%20classification/330px-BBFC_PG_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_PG_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (2019) [*BBFC U 2019*](classifications/images/classification-symbols/BBFC%20classification/330px-BBFC_U_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_U_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (2019) [*BBFC 12 2019*](classifications/images/classification-symbols/BBFC%20classification/250px-BBFC_12_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_12_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (2019) [*BBFC 12A 2019*](classifications/images/classification-symbols/BBFC%20classification/250px-BBFC_12A_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_12A_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (2019) [*BBFC 15 2019*](classifications/images/classification-symbols/BBFC%20classification/250px-BBFC_15_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_15_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (2019) [*BBFC 18 2019*](classifications/images/classification-symbols/BBFC%20classification/250px-BBFC_18_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_18_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (2019) [*BBFC R18 2019*](classifications/images/classification-symbols/BBFC%20classification/250px-BBFC_R18_2019.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_R18_2019.svg (Accessed: 24 December 2026).
- British Board of Film Classification (1970–1982) [*BBFC X 1970–1982*](classifications/images/classification-symbols/BBFC%20classification/330px-BBFC_X_1970_1982.png) [PNG image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:BBFC_X_1970_1982.png (Accessed: 24 December 2026).
- Brooks, S. (2013) [*Not Rated (NR) classification logo*](classifications/images/classification-symbols/nr_logo.png) [PNG image]. Flixified. Available at: https://flixified.blogspot.com/p/movie-ratings-written-in-english.html (Accessed: 24 December 2026).
- Zenphia (2024) [*Unofficial BBFC Belfast 15A 2019*](classifications/images/classification-symbols/BBFC%20classification/Unofficial_BBFC_Belfast_15A_2019.webp) [WEBP image]. Wikimedia Commons. Available at: https://commons.wikimedia.org/wiki/File:Unofficial_BBFC_Belfast_15A_2019.svg (Accessed: 24 December 2026).


**_Online_**

- **TODO:** Add CI materials website

- Django Software Foundation (2025) Django documentation, version 5.2. Available at: https://docs.djangoproject.com/en/5.2/ (Accessed: 16 December 2026).
- Django Software Foundation (n.d.) Database transactions. Django documentation. Available at: https://docs.djangoproject.com/en/5.2/topics/db/transactions/ (Accessed: 17 December 2026).
- Django Software Foundation (n.d.) Database exceptions. Django documentation. Available at: https://docs.djangoproject.com/en/5.2/ref/exceptions/ (Accessed: 17 December 2026).
-Django Software Foundation (n.d.) The Django admin site. Django documentation, version 5.2. Available at: https://docs.djangoproject.com/en/5.2/ref/contrib/admin/ (Accessed: 21 December 2026).
- Django Software Foundation (n.d.) ModelAdmin list filters. Django documentation, version 5.2. Available at: https://docs.djangoproject.com/en/5.2/ref/contrib/admin/filters/ (Accessed: 21 December 2026).
- Pretty Printed (2025) Intro to Customizing the Django Admin Dashboard [YouTube video] Available at: https://www.youtube.com/watch?v=YN_iUb3R5Cs (Accessed: 20 December 2026).
- Python Software Foundation (n.d.) unittest — Unit testing framework. Python documentation. Available at: https://docs.python.org/3/library/unittest.html (Accessed: 17 December 2026).
- MDN Web Docs (Standard for READMEs) Available at: (https://developer.mozilla.org/en-US/docs/Web/JavaScript) (Accessed: **TODO:** **December 2026).

<br>
[Back to top](#pridemediadb)

---

## Acknowledgements

[Back to top](#pridemediadb)

---

## Future Development

[Back to top](#pridemediadb)

---

## Reflections

[Back to top](#pridemediadb)
