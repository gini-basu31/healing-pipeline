# Quick Start Guide
## Get Running in 5 Minutes

This guide will get you up and running with the Self-Healing Data Pipeline in just 5 minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git

## Step 1: Clone & Install (1 minute)

```bash
# Clone the repository
git clone https://github.com/gini-basu31/healing-pipeline.git
cd healing-pipeline

# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

## Step 2: Run the Demo (1 minute)

```bash
# Run the complete demonstration
python demo/run_demo.py
```

**What you'll see:**
- 103 sample records generated with quality issues
- Real-time processing through all pipeline components
- Detection of 255+ issues across 8 types
- Automatic correction attempts
- Quarantine of problematic records
- Detailed statistics and reports

## Step 3: Check the Results (1 minute)

After running the demo, check the generated files:

```bash
# View cleaned data
cat data/sample_customers_cleaned.csv

# View quarantine summary
cat data/quarantine_summary.csv

# View detailed quarantine records
cat data/quarantine_records.json
```

## Step 4: Basic Usage (2 minutes)

Create a simple script to process your own data:

```python
# my_pipeline.py
from healing_pipeline import PipelineOrchestrator
import pandas as pd

# 1. Configure the pipeline
config = {
    'detector': {
        'rules': {
            'null_check_columns': ['email', 'customer_id', 'name'],
            'range_constraints': {
                'age': {'min': 18, 'max': 120},
                'balance': {'min': 0, 'max': 1000000}
            },
            'format_patterns': {
                'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            },
            'duplicate_check_columns': ['customer_id']
        }
    }
}

# 2. Initialize pipeline
pipeline = PipelineOrchestrator(config)

# 3. Load your data
data = pd.read_csv('your_data.csv')

# 4. Process through pipeline
cleaned_data, result = pipeline.process(data)

# 5. View results
print(f"✓ Original records: {result.original_records}")
print(f"✓ Clean records: {result.clean_records}")
print(f"✓ Corrected: {result.corrected_records}")
print(f"✓ Quarantined: {result.quarantined_records}")
print(f"✓ Issues detected: {result.total_issues_detected}")

# 6. Save cleaned data
cleaned_data.to_csv('cleaned_output.csv', index=False)

# 7. Get quarantined records for review
quarantine_df = pipeline.get_quarantined_data()
quarantine_df.to_csv('quarantine_review.csv', index=False)

print("✓ Processing complete!")
```

Run it:
```bash
python my_pipeline.py
```

## Common Use Cases

### Use Case 1: Email Validation & Correction

```python
config = {
    'detector': {
        'rules': {
            'null_check_columns': ['email'],
            'format_patterns': {
                'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            }
        }
    }
}

pipeline = PipelineOrchestrator(config)
cleaned_data, result = pipeline.process(data)
```

### Use Case 2: Age Range Validation

```python
config = {
    'detector': {
        'rules': {
            'range_constraints': {
                'age': {'min': 0, 'max': 150}
            },
            'type_constraints': {
                'age': 'int'
            }
        }
    }
}

pipeline = PipelineOrchestrator(config)
cleaned_data, result = pipeline.process(data)
```

### Use Case 3: Duplicate Detection

```python
config = {
    'detector': {
        'rules': {
            'duplicate_check_columns': ['customer_id', 'email']
        }
    }
}

pipeline = PipelineOrchestrator(config)
cleaned_data, result = pipeline.process(data)
```

### Use Case 4: Comprehensive Quality Check

```python
config = {
    'detector': {
        'rules': {
            'null_check_columns': ['id', 'name', 'email'],
            'type_constraints': {
                'age': 'int',
                'salary': 'float'
            },
            'range_constraints': {
                'age': {'min': 18, 'max': 120},
                'salary': {'min': 0, 'max': 1000000}
            },
            'format_patterns': {
                'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
                'phone': r'^\+\d{1,3}-\d{3}-\d{3}-\d{4}$'
            },
            'duplicate_check_columns': ['id'],
            'referential_constraints': {
                'country': {
                    'valid_values': {'USA', 'Canada', 'UK', 'Germany', 'France'}
                }
            },
            'statistical_thresholds': {
                'z_score': 3.0
            }
        }
    }
}

pipeline = PipelineOrchestrator(config)
cleaned_data, result = pipeline.process(data)
```

## Understanding the Output

### Pipeline Result Object

```python
result = PipelineResult(
    original_records=103,      # Total input records
    clean_records=45,          # Records with no issues
    corrected_records=38,      # Successfully corrected
    quarantined_records=20,    # Sent to quarantine
    total_issues_detected=255, # Total issues found
    total_corrections_attempted=150,  # Corrections tried
    successful_corrections=115,       # Corrections succeeded
    processing_time=0.85,     # Time in seconds
    statistics={...}          # Component statistics
)
```

### Quarantine DataFrame Columns

- `quarantine_id` - Unique identifier
- `record_id` - Original record ID
- `status` - 'active', 'resolved', 'rejected'
- `priority` - 'critical', 'high', 'medium', 'low'
- `business_impact` - Impact assessment
- `quarantine_reason` - Why it was quarantined
- `issue_count` - Number of issues detected
- `correction_attempts` - Number of correction attempts
- `quarantined_at` - Timestamp
- `recovery_options` - Suggested recovery methods

## Next Steps

**Explore More:**
1. Read [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for technical details
2. Review [DRAFT_PATENT_CLAIMS.md](DRAFT_PATENT_CLAIMS.md) for innovations
3. Check [INDEX.md](INDEX.md) for all documentation

**Integrate:**
1. Connect to your data sources
2. Configure detection rules for your domain
3. Set up monitoring and alerts
4. Review quarantine records regularly

**Learn:**
1. Study the demo output for patterns
2. Experiment with different configurations
3. Analyze component statistics
4. Review learning system insights

## Configuration Tips

### Start Simple
Begin with basic rules and expand:
```python
# Start with this
config = {
    'detector': {
        'rules': {
            'null_check_columns': ['critical_field']
        }
    }
}

# Then add more
config['detector']['rules']['range_constraints'] = {...}
config['detector']['rules']['format_patterns'] = {...}
```

### Use Realistic Thresholds
```python
# Too strict - will quarantine too much
'range_constraints': {'age': {'min': 25, 'max': 35}}

# Better - realistic bounds
'range_constraints': {'age': {'min': 18, 'max': 120}}
```

### Monitor and Adjust
```python
# Get pipeline report
report = pipeline.get_pipeline_report()

# Check quarantine rate
if report['overall_metrics']['quarantine_rate'] > 0.2:
    # More than 20% quarantined - adjust thresholds
    print("Consider relaxing some rules")
```

## Troubleshooting

### Issue: High quarantine rate

**Solution:** Review and adjust detection rules to be less strict.

```python
# Check which rules are triggering most
detector_stats = result.statistics['detector']
print(detector_stats['issues_by_type'])

# Adjust the problematic rules
```

### Issue: Low correction success rate

**Solution:** Provide better correction context.

```python
context = {
    'default_value': 'Unknown',
    'min_value': 0,
    'max_value': 1000,
    'expected_type': 'int',
    'reference_map': {'old': 'new'}
}

cleaned_data, result = pipeline.process(data, context=context)
```

### Issue: Processing too slow

**Solution:** Process in batches.

```python
batch_size = 1000
for i in range(0, len(data), batch_size):
    batch = data.iloc[i:i+batch_size]
    cleaned_batch, result = pipeline.process(batch)
    # Save or accumulate results
```

## Performance Tips

1. **Batch Processing** - Process large datasets in chunks
2. **Rule Optimization** - Only enable needed detection rules
3. **Parallel Processing** - Process independent batches in parallel
4. **Learning System** - Let it learn and improve over time

## Support

- **Documentation:** [INDEX.md](INDEX.md)
- **Issues:** GitHub Issues
- **Contact:** [@gini-basu31](https://github.com/gini-basu31)

---

**You're ready to go! 🚀**

The Self-Healing Data Pipeline is now processing your data with:
- ✅ Intelligent detection
- ✅ Automatic correction
- ✅ Zero data loss
- ✅ Complete audit trail

Happy data healing!
