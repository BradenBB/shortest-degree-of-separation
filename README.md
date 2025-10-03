# Analysis of All Strategies

## Goals
The goal of this assignment is to use all that we have learned about different algorithms through the semester to create an algorithm that finds the shortest degree of separation between two different actors using an IMDB dataset.

## Algorithm
I used a simple breadth-first search algorithm that first looks at each element (actor) at a depth of 1 (acting in the same movie) then it moved on to a depth of 2 while alternating looking at actors within a movie and movies that stared the actor. This recuses storing the path taken so it could be printed in the end. This algorithm requires one operation for each actor, movie, and connection making the time complexity O(A + M + C) which aligns with the standard BFS time complexity of O(V + E) which is on the order of O(N) where N is the largest of A, M, and C. The space complexity required each actor name and movie name to be stored making it O(A + M) which is also order O(N) where N is the largest of A, and M.

## Program Overview

### Pseudocode
```
INIT NAME_FILE = 'name.basics.tsv'
INIT TITLE_FILE = 'title.basics.tsv'
INIT PRINCIPALS_FILE = 'title.principals.tsv'
FUNCTION load_titles():
	INIT empty set movie_ids
	INIT empty map id_to_title
	FOR each row in TITLE_FILE:
		IF row == ‘movie’:
			ADD row.ID to MovieIDs
ID_to_Title[row.ID] = row.Title + ' (' + row.Year + ')'
RETURN MovieIDs, ID_to_Title
FUNCTION load_names():
CREATE map Name_to_IDs
	CREATE map ID_to_Name
	FOR each row IN NAME_FILE:
		IF row == 'actor' OR row == 'actress':
			APPEND row.ID to Name_to_IDs[row.Name]
			ID_to_Name[row.ID] = row.Name
	RETURN Name_to_IDs, ID_to_Name
FUNCTION load_principals(MovieIDs):
	CREATE map Person_to_Movies
	CREATE map Movie_to_Persons
	FOR each row IN PRINCIPALS_FILE:
		IF row == 'actor' OR row == 'actress': 
			IF row.MovieID IN MovieIDs:
				APPEND row.MovieID to Person_to_Movies[row.PersonID]
				APPEND row.PersonID to Movie_to_Persons[row.MovieID]
	RETURN Person_to_Movies, Movie_to_Persons
FUNCTION merge_known_for(Person_to_Movies, Movie_to_Persons, KnownFor):
	FOR each personID, titles IN KnownFor:
		FOR each tconst IN titles:
			IF tconst NOT IN Person_to_Movies[personID]:
				APPEND tconst to Person_to_Movies[personID]
				APPEND personID to Movie_to_Persons[tconst]
MovieIDs, ID_to_Title = load_titles()
Name_to_IDs, ID_to_Name = load_names()
Person_to_Movies, Movie_to_Persons = load_principals(MovieIDs)
merge_known_for(Person_to_Movies, Movie_to_Persons, KnownFor)
FUNCTION BFS(startID, targetID):
	CREATE queue; enqueue startID
	CREATE map prev
	CREATE set SeenPersons = {startID}
	CREATE set SeenMovies

	WHILE queue NOT EMPTY:
		person = dequeue
		FOR each movie IN Person_to_Movies[person]:
			IF movie NOT IN SeenMovies:
				ADD movie to SeenMovies
				prev[movie] = person
				FOR each coPerson IN Movie_to_Persons[movie]:
					IF coPerson NOT IN SeenPersons:
						prev[coPerson] = movie
						IF coPerson == targetID:
							RETURN make_path(prev, startID, targetID)
						ADD coPerson to SeenPersons
						enqueue coPerson
	RETURN NONE
FUNCTION make_path(prev, startID, endID):
	path = [endID]
	current = endID
	WHILE current != startID:
		current = prev[current]
		APPEND current to path
	RETURN reverse(path)
FUNCTION BB_people5(S1, S2):
	IF S1 and S2 are not valid actors: 
return
	path = BFS(S1, S2)
	print(path)
FUNCTION BB_jim5(S):
	return BB_people5('Jim Carrey', S)
```

Note: My graph setup and data parsing were combined so I included pseudocode for both.

First, load_titles maps all movie IDs to their respective title. Then load_names maps all actor/actress names to their respective ID and keeps track of their “knownForTitles”. This is because I was having errors where the shortest path was not found when not including known for movies in the actor’s list of movies. Then, load_principals creates a mapping of which actors were in a given movie and which movie a given actor was in. I used defaultdict lists to map these so I could simply enter a name of a movie or actor and if it was not already a key for the given list, nothing would happen (this removes extra logic surrounding checking for valid actor IDs in actor to movie relations and vice versa). Once these mappings are all created, A breadth-first search is able to be done by alternating from actor to movie back and forth until the target actor is found. 

![Figure 1](figure1.png)

Figure 1: Example of how path is constructed + Graph Relation

![Figure 2](figure2.png)

Figure 2: Block Diagram

## Experiment Setup
For the first experiment, I looked at the degree of separation Jim Carrey has with 5 of the main actors in Wicked (2024) and Sonic the Hedgehog 3 (2024). I then found the mean, max, min, median, mode, range, standard deviation, and variance in the degree of separation.

For the second experiment, I looked at the degree of separation between Chris Pratt and the same 5 actors from Wicked (2024) and the same 5 actors from Sonic the Hedgehog 3 (2024). I then continued by finding the same statistics data about the degree of separation as in experiment 1.

## Experiment 1

![Figure 3](figure3.png)

Figure 3: Experiment 1 Bar Graph Sonic

From this experiment, we can see that Jim Carrey’s degree of separation is 1 away for all actors in this movie except Ben Schwartz. This is good for the most part because Jim Carrey was in Sonic the Hedgehog 3 (2024), but the degree of separation between Jim Carrey and Ben Schwartz should be 1. This means that in the IMDB data that I used, either Ben Schwartz was not listed as an actor in Sonic the Hedgehog 3 (2024) or he was classified as a voice actor which was filtered out when I only looked at actors/actresses. Despite this, the algorithm found another path to Ben with a degree of 4.

![Figure 4](figure4.png)

Figure 4: Experiment 1 Bar Graph Wicked

This graph shows us that Jim Carrey has directly starred in a movie with Jeff Goldblum (Earth Girls Are Easy 1988). Because Jeff Goldblum directly stared in Wicked (2024) with all of these other actors, through that path, the degree of separation is:

{Jeff Goldblum degree of separation} + 1 = 2

This graph and experiment show that the algorithm is working perfectly for each of these actors in correctly calculating the degree of separation.

| movie                | mean | max | min | median | std     | var | mode | range |
|----------------------|------|-----|-----|--------|---------|-----|------|-------|
| Sonic the Hedgehog 3 | 1.6  | 4   | 1   | 1      | 1.341641| 1.8 | 1    | 3     |
| Wicked               | 1.8  | 2   | 1   | 2      | 0.447214| 0.2 | 2    | 1     |

Figure 5: Experiment 1 Statistical Results

These statistics confirm everything we saw from the graphs to be accurate.

## Experiment 2

![Figure 6](figure5.png)

Figure 6: Experiment 2 Bar Graph Sonic

This graph verifies some of what was seen in both the Wicked and Sonic parts of experiment 1. Just like the Wicked section of experiment 1, the root actor (Chris Pratt) directly stared in the same movie as another actor which was Idris Elba in Avengers: Infinity War (2018). This then links Chris Pratt to all other actors in this movie with a degree of separation that is:

{Idris Elba degree of separation} + 1 = 2

Just like in the Sonic part of experiment 1, Ben Schwartz has a higher degree of separation than everyone else. This confirms that something is wrong with his name in the dataset provided by IMDB. All of these results further verify the correct functionality of this algorithm.

![Figure 7](figure6.png)

Figure 7: Experiment 2 Bar Graph Wicked

This graph looks the exact same as the bar graph in the Wicked part of experiment 1. Subsequently, this graph also shows a direct relation between the root actor which is Chris Pratt and Jeff Goldblum because both star in Avengers: Infinity War (2018) and Jurassic World Dominion (2022). This also would give all other actors in Wicked (2024) a degree of separation of:

{Jeff Goldblum degree of separation} + 1 = 2

which is consistent with the graph in Figure 7.

| movie                | mean | max | min | median | std     | var | mode | range |
|----------------------|------|-----|-----|--------|---------|-----|------|-------|
| Sonic the Hedgehog 3 | 2.2  | 4   | 1   | 2      | 1.095445| 1.2 | 2    | 3     |
| Wicked               | 1.8  | 2   | 1   | 2      | 0.447214| 0.2 | 2    | 1     |

Figure 8: Experiment 2 Statistical Results

These statistics show the exact same results for Wicked as in experiment 1. This is consistent with the graph and the relation both Chris Pratt and Jim Carrey have with Jeff Goldblum. The Sonic results are higher in most areas because Chris Pratt did not star in Sonic 3 while Jim Carrey did, which gave him an immediate relation with all other actors in Sonic 3 excluding dataset errors.

## Conclusion
All of these experiments can lead us to believe that the IMDB dataset might be slightly flawed in certain aspects. Despite this, a breadth-first search is a really good way to find the closet degree of separation between actors. The accuracy of this algorithm proves efficient and accurate in all errors where dataset errors are absent. The time and space complexity are on the order O(N) which is very good despite some long runtimes and large memory usage caused by the sheer size of the dataset. Another way I thought of setting this up would be a graph with heuristics based on the genre of movie or type of movie a certain actor was known for. This issue was I did not have the data for this and would have had to create my own system for finding heuristics. This method could prove to be more efficient but would be difficult to implement, which is why I chose the method I did for its simplicity.