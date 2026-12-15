# DS2002-Capstone-ACC
Repo for DS 2002 Capstone F26
## Group: Kiersten Bruns, Olivia Dellaglio, Ciara Graves, Camden Lannin, Olympia Sauerwein.
## Source URLs:
**Torvik:** https://barttorvik.com/2027_team_results.csv

**ESPN:** https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard

Each URL is pulled daily. Torvik is downloaded once per day and ESPN is pulled within the notebook. Both are pulled daily, as we need the most recent data for our notebook. **Last pull 12/14/26.**

## Live API:
Link to our live API address with its routes: https://ciaragraves.pythonanywhere.com/docs

## Notebook & Instructions to Run:
Link to notebook (also uploaded in notebook folder): https://drive.google.com/file/d/1TnuvTBR8VHDIeeghUybo99fK3aUZJLKv/view?usp=sharing

Link to shared Google Drive (also uploaded in notebook folder):https://docs.google.com/presentation/d/1J_HlzcaNkisAKxT3QE_QbQ9hiY6jkhUkes5_ontAEUQ/edit?usp=sharing

**Instructions to run:** Run all cells consecutively. If there are issues with uploaded the Torvik file for that day or the file containing all historic data, both are found under the data section. Chunk 4 asks for that days' Torvik file, titled `2027_team_results.csv` in both the Google Drive and "data" folder of this repo. Chunk 5 looks for the historic Torvik data file, titled `2027_team_results_daily.csv` in both the Google Drive and "data" folder of this repo.

## Reflection Questions:
### Q1. The crosswalk. Which names failed to match, how did you fix them, and what would have happened to your answers if one ACC school had gone unmatched?

**Answer:** Our automatic matching code missed 10 schools. Manual matching had to happen for D1 schools:  "Miami": "Miami FL",  "Pitt": "Pittsburgh", "American University": "American",  "Texas A&M-Corpus Christi": "Texas A&M Corpus Chris", "Long Island University": "LIU", "Loyola Maryland": "Loyola MD", "Ole Miss": "Mississippi", "SE Louisiana": "Southeastern Louisiana",  "UAlbany": "Albany", "UConn": "Connecticut". Adams State remains unmatched, but after further research, I discovered that Adams State is a division 2 school, so it should not be included in this list. All 18 ACC schools matched. If one of the ACC schools had not been matched, its rating comparison would be missing or null, and it could make the ranking and record incomplete. It would be missing data, which could hurt all of the schools' ranking accuracy. 

### Q2. A pipeline decision. Choose one decision, such as how you handled unrated opponents, how you estimated possessions, or how you assigned game dates. What else could you have done, and how might your results have changed?

**Answer:** We chose to keep the games against opponents who had no Torvik ratings, and chose to leave the opponents Barthag missing. We then counted the unrated opponents completely separately. The other option would’ve been to remove these games entirely from the analysis and project, but that would remove true wins/losses from the team’s we do have records. We could have assigned unrated opponents a Barthag of zero, but that would treat them as the weakest possible teams and make schedules look easier, therefore not boosting the rank very much. We chose to keep the games while reporting the missing ratings so we could keep the most of the results without acting like we know the opponents ratings. 

### Q3. Trust. If your pipeline ran automatically every morning for the rest of the season, what would break first, and how would you find out?

**Answer:** The first thing that could break is the matching of the team names between ESPN and Torvik. If ESPN or Torvik changed how it codified any of the ACC team names in a way that the pipeline does not automatically fix to match then the pipeline could break. We have in the pipeline for an error to be raised if there are any unmatched of the 18 ACC teams, so if anything changed the notebook wouldn’t run or produce accurate comparisons. We had added manual matching for names that did not fit the automatic matching pipeline, so if something were to change or be abbreviated differently, we would check both sources and add a manual match. Without doing that check, a team and its games could be left out, which would distort our record, rankings, and SOS results. 

### Q4. Your numbers and Torvik's. Describe a place where your own calculation and Torvik's rating told different stories. Which did you believe, and why?

**Answer:** In question 2, the metrics on strength of schedule disagreed with Torvik’s SOS ranking. Our calculation was average opponent barthag, which was calculated by adding up all opponent barthags, and then dividing by the number of opponents–a simple mean calculation. For example, we ranked Louisville as #1, with a 0.7026 average opponent Barthag, vs Torvik’s #12 ranking. The values differ because our calculation takes a siple, unweighted average and drops unrated opponents. In contrast, Torvik’s SOS metric is more complex, accounting for game location and uses a probability based formula rather than a raw mean. 

### Q5. Teamwork. How did your team divide the work, and what would you change with another week?
**Answer:** Our team chose to divide the work equally across all five members. Kiersten worked to make the Torvik CSV data and the ESPN JSON data work as a collective. Camden wrote the pipeline necessary to extract and analyze our data, as well creating the `acc.db` file. From there, Olivia answered questions 1 and 2, Ciara answered questions 3 and 4, and Olympia answered questions 5 and 6. Ciara published the API and Camden confirmed it was live. We worked together to review each other's code, help answer questions, provide feedback, and create the presentation. Each member brought different strengths to help create a well-rounded team, keeping our repo structured and questions answered thoroughly. Given another week, we wouldn't change much, but we would have each team member audit a new part of the notebook.

## Presentation Video
Link to our recorded presentation: https://www.youtube.com/watch?v=l3msBJdJov0
Recorded December 14, 2026.
