import pymongo
from termcolor import colored


def print_collections(col1, col2):
    print(colored("Collection One:" , "yellow"))
    for doc in col1.find():
        print(doc)
    print(colored("Collection Two:" , "yellow"))
    for doc in col2.find():
        print(doc)

def main():
    # Connect to MongoDB
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    
    # Create database
    db = client["mis_task_db"]
    
    # Define collections
    col1 = db["first"]
    col2 = db["second"]
    
    # Ensure collections are empty
    col1.delete_many({})
    col2.delete_many({})
    
    # Create 3 documents with dummy data
    print(colored("Step 1: Create collections and insert 3 documents each" , "green"))
    docs1 = [
        {"_id": 1, "name": "Doc1_Col1"},
        {"_id": 2, "name": "Doc2_Col1"},
        {"_id": 3, "name": "Doc3_Col1"}
    ]
    
    docs2 = [
        {"_id": 1, "name": "Doc1_Col2"},
        {"_id": 2, "name": "Doc2_Col2"},
        {"_id": 3, "name": "Doc3_Col2"}
    ]
    
    col1.insert_many(docs1)
    col2.insert_many(docs2)
    
    print_collections(col1, col2)

    # Delete document with _id = 3
    print(colored("\nStep 2: Delete at least one document from each collection", "green"))

    col1.delete_one({"_id": 3})
    col2.delete_one({"_id": 3})

    print_collections(col1, col2)

    # Update documents to add 'Score' array
    print(colored("\nStep 3: Update at least two documents [add an array called 'Score']" , "green"))
    
    initial_scores = [1, 1, 1, 1] 
    
    col1.update_many(
        {"_id": {"$in": [1, 2]}},
        {"$set": {"Score": list(initial_scores)}}
    )
    col2.update_many(
        {"_id": {"$in": [1, 2]}},
        {"$set": {"Score": list(initial_scores)}}
    )

    print_collections(col1, col2)

    print(colored("\nStep 4: Conditional Update based on _id", "green"))

    # Logic for Collection 1
    col1.update_one(
        {"_id": 1},
        {"$set": {"Score.2": 5}}
    )
    col1.update_many(
        {"_id": {"$ne": 1}, "Score": {"$exists": True}},
        {"$set": {"Score.3": 6}}
    )

    # Logic for Collection 2
    col2.update_one(
        {"_id": 1},
        {"$set": {"Score.2": 5}}
    )
    col2.update_many(
        {"_id": {"$ne": 1}, "Score": {"$exists": True}},
        {"$set": {"Score.3": 6}}
    )

    print_collections(col1, col2)

    print(colored("\nStep 5: Multiply each element in 'Score' by 20" , "green"))
    for col in [col1, col2]:
        cursor = col.find({"Score": {"$exists": True}})
        for doc in cursor:
            new_scores = [x * 20 for x in doc["Score"]]
            col.update_one(
                {"_id": doc["_id"]},
                {"$set": {"Score": new_scores}}
            )

    print_collections(col1, col2)

if __name__ == "__main__":
    main()
