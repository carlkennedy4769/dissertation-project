#!/bin/bash

# Store merge commits in an array
MERGES=(
"0c91662bec97ffa125d26b977beb77fd27736f67"
"78a9f4881f3db3e4ab3394e17bd876d9857ebb9e"
"905fb90cf54efd4b97988d92249af93bb98a0953"
"29ebff813c00bcfd7392d4a1eec22e25f8c7d9fa"
"c0067f2535c4786524098e01579e49beffe8898e"
"65a08e21bc15d21fd16ae41a3e5fbe95d29bee2c"
"cbb85ac83c145a5524de34dc746a5f7ed8eb0c22"
"8b88ae34d0f5bedbd9066e6d75f971cfce5eca43"
"fb14b57beadad039e742baabb81b67f9ffda7aaf"
"3f34cf3a0768b342015768c1cc96db6a318dc592"
"22c5a39223788a16d7e839326fcead09aedf035b"
)

AUTHOR="40334034"
OUTPUT_FILE="my_merge_contributions.txt"

echo "Extracting commits by $AUTHOR from merge branches:" > $OUTPUT_FILE

# For each merge, find the commits that were included in it
for merge in "${MERGES[@]}"; do
    # Get the merge date and message
    merge_info=$(git show --no-patch --format="%ad - %s" --date=short $merge)
    echo -e "\n\n==========================================" >> $OUTPUT_FILE
    echo "MERGE: $merge - $merge_info" >> $OUTPUT_FILE
    echo "==========================================" >> $OUTPUT_FILE
    
    # Find the merge's parent commits
    parent1=$(git show --no-patch --format="%P" $merge | cut -d' ' -f1)
    parent2=$(git show --no-patch --format="%P" $merge | cut -d' ' -f2)
    
    # Find all commits that were in this merge (between parent2 and merge)
    # that were authored by you
    echo -e "\nYour commits in this merge:" >> $OUTPUT_FILE
    git log --author="$AUTHOR" --no-merges --pretty=format:"%h - %ad - %s" --date=short $parent1..$parent2 >> $OUTPUT_FILE
    
    # Optional: Extract the actual changes for each commit
    echo -e "\n\nFiles changed in this merge:" >> $OUTPUT_FILE
    git log --author="$AUTHOR" --no-merges --name-only --pretty=format:"%h - %ad" --date=short $parent1..$parent2 >> $OUTPUT_FILE
done

echo -e "\n\nExtraction complete. Results saved to $OUTPUT_FILE"