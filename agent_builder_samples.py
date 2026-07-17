"""
Test samples for Agent Builder section
"""

# ============================================================
# SAMPLE CUSTOM AGENTS TO CREATE
# ============================================================
SAMPLE_CUSTOM_AGENTS = [
    {
        "name": "Data Cleaner",
        "framework": "autogen",
        "description": "Cleans and validates raw data, handles missing values, normalizes formats, removes duplicates",
        "capabilities": "parse, validate, transform, normalize, deduplicate",
        "avg_tokens": 1500,
        "cost_per_1k": 0.002,
        "memory": ["short_term", "episodic"],
        "icon": "🧹",
    },
    {
        "name": "Document Summarizer",
        "framework": "langgraph",
        "description": "Extracts key insights from long documents, generates executive summaries, identifies action items",
        "capabilities": "summarize, extract, analyze, highlight",
        "avg_tokens": 2800,
        "cost_per_1k": 0.003,
        "memory": ["long_term"],
        "icon": "📄",
    },
    {
        "name": "Image Analyzer",
        "framework": "autogen",
        "description": "Processes images, extracts text (OCR), identifies objects, generates descriptions",
        "capabilities": "ocr, detect, describe, classify",
        "avg_tokens": 3500,
        "cost_per_1k": 0.004,
        "memory": ["short_term", "long_term"],
        "icon": "🖼️",
    },
    {
        "name": "Sentiment Analyzer",
        "framework": "langgraph",
        "description": "Analyzes text sentiment, detects emotions, identifies tone, scores positivity/negativity",
        "capabilities": "analyze, score, classify, detect",
        "avg_tokens": 1200,
        "cost_per_1k": 0.0015,
        "memory": ["short_term"],
        "icon": "😊",
    },
    {
        "name": "Translation Agent",
        "framework": "langgraph",
        "description": "Translates text between languages, preserves context, handles idioms and cultural nuances",
        "capabilities": "translate, localize, adapt, preserve",
        "avg_tokens": 2000,
        "cost_per_1k": 0.0025,
        "memory": ["long_term", "episodic"],
        "icon": "🌍",
    },
    {
        "name": "Code Reviewer",
        "framework": "autogen",
        "description": "Reviews code for bugs, security issues, performance problems, suggests improvements",
        "capabilities": "review, analyze, suggest, validate",
        "avg_tokens": 4000,
        "cost_per_1k": 0.005,
        "memory": ["short_term", "episodic"],
        "icon": "🔍",
    },
    {
        "name": "Meeting Scheduler",
        "framework": "langgraph",
        "description": "Coordinates meeting times, checks availability, sends invites, handles rescheduling",
        "capabilities": "schedule, coordinate, notify, reschedule",
        "avg_tokens": 1800,
        "cost_per_1k": 0.002,
        "memory": ["short_term", "long_term"],
        "icon": "📅",
    },
    {
        "name": "Report Generator",
        "framework": "autogen",
        "description": "Creates structured reports from data, generates charts, formats documents, exports to PDF",
        "capabilities": "generate, format, chart, export",
        "avg_tokens": 3200,
        "cost_per_1k": 0.004,
        "memory": ["short_term"],
        "icon": "📊",
    },
]

# ============================================================
# TEST SCENARIOS FOR AGENT BUILDER
# ============================================================
TEST_SCENARIOS = [
    {
        "scenario": "Create Minimal Agent",
        "inputs": {
            "name": "Simple Bot",
            "framework": "langgraph",
            "description": "A basic agent",
            "capabilities": "respond",
            "avg_tokens": 500,
        },
        "expected": "Agent created successfully with minimal config",
    },
    {
        "scenario": "Create Full-Featured Agent",
        "inputs": {
            "name": "Enterprise Assistant",
            "framework": "autogen",
            "description": "Comprehensive enterprise assistant with multiple capabilities",
            "capabilities": "query, analyze, report, notify, schedule",
            "avg_tokens": 4500,
        },
        "expected": "Agent created with full feature set",
    },
    {
        "scenario": "Test Token Range Boundaries",
        "inputs": {
            "name": "Token Test Agent",
            "framework": "langgraph",
            "description": "Testing token slider boundaries",
            "capabilities": "test",
            "avg_tokens": 200,  # Minimum
        },
        "expected": "Agent created with minimum tokens",
    },
    {
        "scenario": "Test Token Range Maximum",
        "inputs": {
            "name": "Heavy Token Agent",
            "framework": "autogen",
            "description": "Testing maximum token usage",
            "capabilities": "process, analyze",
            "avg_tokens": 5000,  # Maximum
        },
        "expected": "Agent created with maximum tokens",
    },
    {
        "scenario": "Empty Name Validation",
        "inputs": {
            "name": "",
            "framework": "langgraph",
            "description": "Should fail validation",
            "capabilities": "test",
            "avg_tokens": 1000,
        },
        "expected": "Form should not submit or show error",
    },
    {
        "scenario": "Long Description",
        "inputs": {
            "name": "Verbose Agent",
            "framework": "langgraph",
            "description": "A" * 500,  # Very long description
            "capabilities": "process",
            "avg_tokens": 1000,
        },
        "expected": "Agent created, description stored correctly",
    },
    {
        "scenario": "Multiple Capabilities",
        "inputs": {
            "name": "Multi-Cap Agent",
            "framework": "autogen",
            "description": "Agent with many capabilities",
            "capabilities": "parse, validate, transform, analyze, report, notify, schedule, export, import, sync",
            "avg_tokens": 3000,
        },
        "expected": "All capabilities parsed and stored",
    },
]

# ============================================================
# PRE-BUILT LIBRARY TEST DATA
# ============================================================
PREBUILT_LIBRARY_TESTS = [
    {
        "agent": "Web Researcher",
        "checks": [
            "Icon displays correctly (🌐)",
            "Type shows 'langgraph'",
            "Description is visible",
            "Avg tokens: 2400",
            "Cost per 1K: $0.003",
            "Capabilities: search, summarize, cite",
            "Memory: short_term, long_term",
            "State machine table shows 5 states",
        ],
    },
    {
        "agent": "Code Executor",
        "checks": [
            "Icon displays correctly (💻)",
            "Type shows 'autogen'",
            "AutoGen team roles displayed",
            "Roles: AssistantAgent, UserProxyAgent, CodeExecutor",
            "Avg tokens: 3200",
            "Memory includes episodic",
        ],
    },
]

# ============================================================
# FORM VALIDATION TESTS
# ============================================================
VALIDATION_TESTS = [
    {
        "test": "Required Fields",
        "field": "name",
        "invalid_values": ["", "   ", None],
        "expected": "Form should not submit",
    },
    {
        "test": "Token Range",
        "field": "avg_tokens",
        "valid_range": (200, 5000),
        "step": 100,
        "expected": "Slider only accepts values in range",
    },
    {
        "test": "Framework Selection",
        "field": "framework",
        "valid_options": ["langgraph", "autogen"],
        "expected": "Only these two options available",
    },
    {
        "test": "Capabilities Parsing",
        "field": "capabilities",
        "test_inputs": [
            ("parse, validate", ["parse", "validate"]),
            ("parse,validate", ["parse", "validate"]),
            ("  parse  ,  validate  ", ["parse", "validate"]),
            ("parse", ["parse"]),
            ("", []),
        ],
        "expected": "Capabilities split and trimmed correctly",
    },
]

# ============================================================
# UI INTERACTION TESTS
# ============================================================
UI_TESTS = [
    {
        "test": "Expand/Collapse Agent",
        "action": "Click on agent expander in Pre-built Library",
        "expected": "Details expand/collapse smoothly",
    },
    {
        "test": "Tab Switching",
        "action": "Switch between 'Pre-built Library' and 'Custom Agent' tabs",
        "expected": "Content updates without page reload",
    },
    {
        "test": "Form Reset",
        "action": "Submit form, then navigate away and back",
        "expected": "Form fields reset to defaults",
    },
    {
        "test": "Success Message",
        "action": "Submit valid custom agent form",
        "expected": "Green success message appears with agent JSON",
    },
]

# ============================================================
# SAMPLE FORM INPUTS FOR QUICK TESTING
# ============================================================
QUICK_TEST_INPUTS = {
    "test_1": {
        "name": "Quick Test Agent",
        "framework": "langgraph",
        "description": "Simple test agent for validation",
        "capabilities": "test, validate",
        "avg_tokens": 1000,
    },
    "test_2": {
        "name": "Complex Agent",
        "framework": "autogen",
        "description": "Multi-purpose agent with advanced capabilities",
        "capabilities": "analyze, process, transform, report, notify",
        "avg_tokens": 3500,
    },
    "test_3": {
        "name": "Minimal Agent",
        "framework": "langgraph",
        "description": "Basic agent",
        "capabilities": "respond",
        "avg_tokens": 500,
    },
}

# ============================================================
# EXPECTED OUTPUTS
# ============================================================
EXPECTED_OUTPUTS = {
    "success_message": "✅ Agent '{name}' registered ({framework}).",
    "json_structure": {
        "name": "string",
        "framework": "string (langgraph|autogen)",
        "description": "string",
        "capabilities": "list of strings",
        "avg_tokens": "integer",
    },
}

# ============================================================
# USAGE INSTRUCTIONS
# ============================================================
USAGE = """
AGENT BUILDER TEST GUIDE
========================

1. TEST PRE-BUILT LIBRARY:
   - Go to "🧩 Agent Builder" section
   - Click "📦 Pre-built Library" tab
   - Expand each agent to verify:
     * Icon displays correctly
     * Framework type shown
     * All metadata present
     * State machine (LangGraph) or team roles (AutoGen) displayed

2. TEST CUSTOM AGENT CREATION:
   - Click "🛠️ Custom Agent" tab
   - Use QUICK_TEST_INPUTS above for rapid testing
   - Try each TEST_SCENARIO
   - Verify success message appears
   - Check JSON output structure

3. TEST FORM VALIDATION:
   - Try submitting with empty name
   - Test token slider boundaries (200-5000)
   - Enter various capability formats
   - Verify form handles edge cases

4. TEST UI INTERACTIONS:
   - Expand/collapse agents
   - Switch between tabs
   - Submit multiple forms
   - Verify state management

5. VERIFY DATA STRUCTURE:
   - Check capabilities are split correctly
   - Verify token counts are integers
   - Ensure framework selection works
   - Confirm description stored properly

SAMPLE INPUTS:
Use QUICK_TEST_INPUTS dictionary for rapid form filling.
"""

# ============================================================
# AUTOMATED TEST FUNCTION
# ============================================================
def run_agent_builder_tests():
    """Print test results for manual verification"""
    print(USAGE)
    print("\n" + "=" * 60)
    print("AGENT BUILDER TEST SAMPLES")
    print("=" * 60)
    
    print("\n📦 PRE-BUILT LIBRARY TESTS:")
    for test in PREBUILT_LIBRARY_TESTS:
        print(f"\n  Agent: {test['agent']}")
        for check in test['checks']:
            print(f"    ✓ {check}")
    
    print("\n\n🛠️ CUSTOM AGENT SAMPLES:")
    for i, agent in enumerate(SAMPLE_CUSTOM_AGENTS, 1):
        print(f"\n  {i}. {agent['icon']} {agent['name']}")
        print(f"     Framework: {agent['framework']}")
        print(f"     Tokens: {agent['avg_tokens']}")
        print(f"     Capabilities: {agent['capabilities']}")
    
    print("\n\n🧪 TEST SCENARIOS:")
    for i, scenario in enumerate(TEST_SCENARIOS, 1):
        print(f"\n  {i}. {scenario['scenario']}")
        print(f"     Expected: {scenario['expected']}")
    
    print("\n\n⚡ QUICK TEST INPUTS:")
    for key, inputs in QUICK_TEST_INPUTS.items():
        print(f"\n  {key}:")
        print(f"     Name: {inputs['name']}")
        print(f"     Framework: {inputs['framework']}")
        print(f"     Tokens: {inputs['avg_tokens']}")

if __name__ == "__main__":
    run_agent_builder_tests()