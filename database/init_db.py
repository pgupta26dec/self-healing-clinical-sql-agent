import duckdb

def setup_database(db_path: str = "clinical_trials.db"):
    """Initializes the DuckDB schema for clinical trial operations."""
    conn = duckdb.connect(db_path)
    
    # 1. Trials Table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS trials (
            trial_id INTEGER PRIMARY KEY, 
            trial_name VARCHAR, 
            phase VARCHAR, 
            target_enrollment INTEGER, 
            status VARCHAR
        );
    """)
    
    # 2. Sites Table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sites (
            site_id INTEGER PRIMARY KEY, 
            trial_id INTEGER, 
            country VARCHAR, 
            principal_investigator VARCHAR
        );
    """)
    
    # 3. Patients Table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            patient_id INTEGER PRIMARY KEY, 
            site_id INTEGER, 
            enrollment_date DATE, 
            status VARCHAR
        );
    """)
    
    # 4. Adverse Events Table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS adverse_events (
            event_id INTEGER PRIMARY KEY, 
            patient_id INTEGER, 
            report_date DATE, 
            severity_level VARCHAR,
            is_resolved BOOLEAN
        );
    """)
    
    print(f"Successfully initialized schema at {db_path}")
    conn.close()

if __name__ == "__main__":
    setup_database()