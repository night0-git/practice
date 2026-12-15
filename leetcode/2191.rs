struct Solution;

impl Solution {
    pub fn sort_jumbled(mapping: Vec<i32>, mut nums: Vec<i32>) -> Vec<i32> {
        nums.sort_by_cached_key(|&num| {
            let mut n = num;
            let mut power = 1;
            while n / power >= 10 {
                power *= 10;
            }
            let mut mapped = 0;
            while power > 0 {
                mapped = mapped * 10 + mapping[(n / power) as usize];
                n %= power;
                power /= 10;
            }
            mapped
        });
        nums
    }
}

fn main() {
    assert_eq!(
        Solution::sort_jumbled(
            vec![8, 9, 4, 0, 2, 1, 3, 5, 7, 6],
            vec![991, 338, 38]
        ),
        vec![338, 38, 991]
    );
    assert_eq!(
        Solution::sort_jumbled(
            vec![0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            vec![789, 456, 123]
        ),
        vec![123, 456, 789]
    );
}
