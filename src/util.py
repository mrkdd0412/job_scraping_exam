from fuzzywuzzy import fuzz
from .company_blacklist import company_blacklist

class Util:
    def __init__(self):
        self.threshold_score = 30
    def _calculateFuzzySimilarity(self, str1, str2):
        """Calculate similarity using fuzzy string matching"""
        # Multiple comparison methods
        ratio = fuzz.ratio(str1.lower(), str2.lower())
        partial_ratio = fuzz.partial_ratio(str1.lower(), str2.lower())
        token_sort_ratio = fuzz.token_sort_ratio(str1.lower(), str2.lower())
        token_set_ratio = fuzz.token_set_ratio(str1.lower(), str2.lower())
        
        # Return the best score
        return max(ratio, partial_ratio, token_sort_ratio, token_set_ratio)

    def isSimilarJobFuzzy(self, job_title, target_job_title):
        """Check similarity using fuzzy matching"""
        score = self._calculateFuzzySimilarity(job_title.strip(), target_job_title)
        return score > self.threshold_score
    
    def isCompanyBlacklisted(self, company_name):
        return company_name.strip() in company_blacklist

util = Util()