struct Solution;
impl Solution {
    pub fn remove_outer_parentheses(s: String) -> String {
        let mut new = String::new();
        let mut cnt = 0;
        for c in s.chars() {
            if c == '(' {
                if cnt != 0 {
                    new.push(c);
                }
                cnt += 1;
            } else {
                cnt -= 1;
                if cnt != 0 {
                    new.push(c);
                }
            }
        }

        new
    }
}
