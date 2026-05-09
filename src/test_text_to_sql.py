import sqlite3
from pathlib import Path
from sql_generator import SQLGenerator
from query_validator import QueryValidator
import time

def test_text_to_sql():
    db_path = Path(__file__).parent.parent / 'data' / 'cloudcart.db'
    
    if not db_path.exists():
        print("database not found")
        return
    
    generator = SQLGenerator()
    validator = QueryValidator()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    test_questions = [
        "What were our top 5 products last month?",
        "Show me revenue by country",
        "Which customers haven't ordered in 90 days?",
        "What is the total revenue for completed orders?",
        "How many customers do we have by segment?",
        "What are the top 3 product categories by revenue?",
        "Show me monthly revenue trend for 2024",
        "Which products are out of stock?",
        "What is the average order value?",
        "List customers with lifetime value over $50000",
        "How many orders were cancelled last month?",
        "What is the most popular payment method?",
        "Show me top 5 customers by total spending",
        "What percentage of customers are churned?",
        "Which supplier has the most products?"
    ]
    
    print("=" * 80)
    print("TEXT-TO-SQL ENGINE TEST")
    print("=" * 80)
    print(f"\ntesting {len(test_questions)} business questions\n")
    
    successful = 0
    failed = 0
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n[{i}/{len(test_questions)}] Question: {question}")
        print("-" * 80)
        
        try:
            sql_query = generator.generate_sql(question)
            
            if sql_query.startswith("ERROR"):
                print(f"❌ Generation failed: {sql_query}")
                failed += 1
                continue
            
            print(f"Generated SQL:\n{sql_query}\n")
            
            is_valid, message = validator.validate(sql_query)
            
            if not is_valid:
                print(f"❌ Validation failed: {message}")
                failed += 1
                continue
            
            sql_query = validator.sanitize(sql_query)
            
            start_time = time.time()
            cursor.execute(sql_query)
            results = cursor.fetchall()
            execution_time = time.time() - start_time
            
            print(f"✓ Query executed successfully")
            print(f"✓ Execution time: {execution_time:.3f}s")
            print(f"✓ Rows returned: {len(results)}")
            
            if len(results) > 0:
                print(f"\nSample results (first 3 rows):")
                for row in results[:3]:
                    print(f"  {row}")
            else:
                print("\nNo results returned")
            
            successful += 1
            
        except sqlite3.Error as e:
            print(f"❌ SQL execution error: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"❌ Unexpected error: {str(e)}")
            failed += 1
        
        time.sleep(15)
    
    conn.close()
    
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print(f"Total questions: {len(test_questions)}")
    print(f"✓ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    accuracy = (successful / len(test_questions)) * 100
    print(f"Accuracy: {accuracy:.1f}%")
    print("=" * 80)
    
    if accuracy >= 85:
        print("\n🎉 TARGET ACHIEVED: 85%+ accuracy!")
    elif accuracy >= 70:
        print("\n⚠️  Good progress, but needs improvement")
    else:
        print("\n❌ Accuracy below target, prompt engineering needed")

if __name__ == '__main__':
    test_text_to_sql()