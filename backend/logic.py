def evaluate_eligibility(scheme, user_data):
    """
    Evaluates if a user is eligible for a scheme based on basic rules.
    Returns: (is_eligible, reason_string)
    """
    eligibility = scheme.get('eligibility', {})
    
    # Check age
    user_age = user_data.get('age')
    if user_age is not None:
        try:
            user_age = int(user_age)
            min_age = eligibility.get('min_age')
            max_age = eligibility.get('max_age')
            
            if min_age is not None and user_age < min_age:
                return False, f"Age too low (Minimum is {min_age})"
            if max_age is not None and user_age > max_age:
                return False, f"Age too high (Maximum is {max_age})"
        except ValueError:
            pass # Invalid age format

    # Check income
    user_income = user_data.get('income')
    if user_income is not None:
        try:
            user_income = int(user_income)
            max_income = eligibility.get('max_income')
            
            if max_income is not None and user_income > max_income:
                return False, f"Income exceeds the limit (Maximum is {max_income})"
        except ValueError:
            pass # Invalid income format

    # Check gender
    user_gender = user_data.get('gender')
    if user_gender is not None and user_gender.strip() != "":
        required_gender = eligibility.get('gender')
        if required_gender is not None and user_gender.lower() != required_gender.lower():
            return False, f"Scheme is restricted to {required_gender.lower()}s"

    # Check occupation
    user_occupation = user_data.get('occupation')
    if user_occupation is not None and user_occupation.strip() != "":
        allowed_occupations = eligibility.get('occupations', [])
        # Normalizing
        if allowed_occupations and user_occupation.lower() not in allowed_occupations:
            # We don't instantly disqualify, but it's a strongly negative signal for simple filter
            return False, f"Occupation '{user_occupation}' not listed in primary target (targets: {', '.join(allowed_occupations)})"

    return True, "Meets basic criteria based on provided profile."

def filter_schemes(schemes, user_data):
    """
    Given a list of schemes, returns schemes with added 'eligible_status' and 'eligible_reason'
    """
    results = []
    for s in schemes:
        is_eligible, reason = evaluate_eligibility(s, user_data)
        scheme_copy = s.copy()
        scheme_copy['is_eligible'] = is_eligible
        scheme_copy['eligibility_reason'] = reason
        results.append(scheme_copy)
    return results
