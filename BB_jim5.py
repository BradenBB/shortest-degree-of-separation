# Braden Burgener
# CS456 Analysis of Algorithms
# The Disgn I chose for my algorithm was a simple breadth-first search (BFS)

import csv
from collections import defaultdict, deque

# Define directory/name of files (all my files are in the same folder as the .py file)
NAME_FILE = 'name.basics.tsv'
TITLE_FILE = 'title.basics.tsv'
PRINCIPALS_FILE = 'title.principals.tsv'

# Load titles from IMDB title.basics.tsv given their ID (tconst)
def load_titles(title_file=TITLE_FILE):
    movie_ids = set()
    id_to_title = {}

    # Read each row and filter by titleType
    with open(title_file, 'r', encoding='utf-8', errors='ignore') as fp:
        reader = csv.DictReader(fp, delimiter='\t')
        for row in reader:
            if row.get('titleType') == 'movie':  # only real movies
                t = row['tconst']
                movie_ids.add(t)
                # build display title + year
                yr = row.get('startYear', '\\N')
                yr = yr if yr != '\\N' else '####'
                nm = row.get('primaryTitle', 'Unknown')
                id_to_title[t] = f"{nm} ({yr})"
    return movie_ids, id_to_title

# Read name.basics.tsv to find list of movies each actor/actress has been in
def load_names(name_file=NAME_FILE, movie_ids=None):
    # Init new defaultdict list (allows items (names) to be appended without checking if item is an index of the list yet. Saves time)
    name_to_ids = defaultdict(list)
    id_to_name  = {}
    known_for   = defaultdict(list)

    # Parse each person row
    with open(name_file, 'r', encoding='utf-8', errors='ignore') as fp:
        reader = csv.DictReader(fp, delimiter='\t')
        for row in reader:
            prof = row.get('primaryProfession') or ''
            # Only add actors or actresses
            if 'actor' in prof or 'actress' in prof:
                pid = row['nconst']
                nm  = row['primaryName']
                name_to_ids[nm].append(pid)
                id_to_name[pid] = nm
                # get their knownForTitles (comma list of IDs)
                for t in (row.get('knownForTitles') or '').split(','):
                    if movie_ids and t in movie_ids:
                        known_for[pid].append(t)
    return name_to_ids, id_to_name, known_for

# Load the full actor->movie and movie->actor maps
def load_principals(principals_file=PRINCIPALS_FILE, movie_ids=None):
    actor_to_movies = defaultdict(list)
    movie_to_actors = defaultdict(list)

    with open(principals_file, 'r', encoding='utf-8', errors='ignore') as fp:
        reader = csv.DictReader(fp, delimiter='\t')
        for row in reader:
            # only need to look at cast roles
            if row.get('category') in ('actor','actress'):
                id = row['tconst']
                p = row['nconst']
                # only look at movies
                if movie_ids is None or id in movie_ids:
                    actor_to_movies[p].append(id)
                    movie_to_actors[id].append(p)
    return actor_to_movies, movie_to_actors

# Combine knownForTitles with real name
def merge_known_for(actor_to_movies, movie_to_actors, known_for):
    for pid, titles in known_for.items():
        for t in titles:
            # If that edge doesn't already exist, add it
            if t not in actor_to_movies[pid]:
                actor_to_movies[pid].append(t)
                movie_to_actors[t].append(pid)

# Load titles from IMDB title.basics.tsv given their ID (tconst)
MOVIE_IDS, ID_TO_TITLE = load_titles()
# Read name.basics.tsv to find list of movies each actor/actress has been in
NAME_TO_IDS, ID_TO_NAME, KNOWN_FOR = load_names(movie_ids=MOVIE_IDS)
# Load the full actor->movie and movie->actor maps
ACTOR_TO_MOVIES, MOVIE_TO_ACTORS = load_principals(movie_ids=MOVIE_IDS)

merge_known_for(ACTOR_TO_MOVIES, MOVIE_TO_ACTORS, KNOWN_FOR)

# BFS but instead of going from node to node, it alternates from actor to movie to actor and so on until target actor is found
def BFS(start, target):
    # Last in, First out
    # Start with original actor
    queue = deque([start])
    # Store list of previous visits
    prev = {}
    # Don't want to loop
    # Store list of visited actors
    visited_actors = {start}
    # Store list of visited movies
    visited_movies = set()

    # Only stop looking when all actors in the queue have been exhausted
    while queue:
        actor = queue.popleft()
        # For each movie this actor is in
        for movie in ACTOR_TO_MOVIES.get(actor, []):
            # Ensure we are moving to a new movie so no looping occures
            if movie not in visited_movies:
                visited_movies.add(movie)
                prev[movie] = actor
                # Queue all actors in the current movie and check if they are the target
                for actor2 in MOVIE_TO_ACTORS.get(movie, []):
                    # Ensure we are moving to a new actor so no looping occures
                    if actor2 not in visited_actors:
                        prev[actor2] = movie
                        if actor2 == target:
                            return make_path(prev, start, target)
                        visited_actors.add(actor2)
                        queue.append(actor2)
    return None

# backtrack from end to start to make path to solution
def make_path(prev, start, end):
    p = [end]
    cur = end
    while cur != start:
        cur = prev[cur]
        p.append(cur)
    return list(reversed(p))

# Show each actor->actor step with the movie title
def print_path(path, S):
    steps = len(path)//2
    if not steps:
        print(f"Degree of separation is 0: it's only {S}.")
        return
    for i in range(steps):
        S1 = ID_TO_NAME[path[2*i]]
        movie = ID_TO_TITLE[path[2*i+1]]
        S2 = ID_TO_NAME[path[2*i+2]]
        print(f"• {S1} and {S2} both show up in '{movie}'")

# Find separation between two actors using IMDB data
def BB_people5(S1, S2):
    i1 = NAME_TO_IDS.get(S1, [])
    i2 = NAME_TO_IDS.get(S2, [])
    if not i1 or not i2:
        print("Ensure names are valid actors")
        return
    path = BFS(i1[0], i2[0])
    if not path:
        print(f"No connection between {S1} and {S2}.")
    else:
        print(f"Separation between {S1} and {S2}: {len(path)//2}")
        print_path(path, S1)
    # Return degree of separation
    return len(path)//2

def BB_jim5(S):
    # Run BB_people5 for Jim Carrey and actor S
    return BB_people5('Jim Carrey', S)

def main():
    D = BB_jim5('Jeff Daniels')

if __name__ == '__main__':
    main()
