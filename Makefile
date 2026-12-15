CF_DIR  := codeforces
LC_DIR  := leetcode
OUT_DIR := build
INPUT   := input.txt

CC        := gcc
CFLAGS    := -O2 -Wall -Wextra -std=c17
CXX       := g++
CXXFLAGS  := -O2 -Wall -Wextra -std=c++23
RUSTC     := rustc
RUSTFLAGS := -O --edition 2024 -A dead_code

CF_SRCS := $(wildcard $(CF_DIR)/*.c $(CF_DIR)/*.cpp $(CF_DIR)/*.rs)
LC_SRCS := $(wildcard $(LC_DIR)/*.c $(LC_DIR)/*.cpp $(LC_DIR)/*.rs)
SRCS    := $(CF_SRCS) $(LC_SRCS)

RESERVED    := all fetch rand clean no-sources
CF_PROBLEMS := $(filter-out $(RESERVED),$(sort $(basename $(notdir $(CF_SRCS)))))
LC_PROBLEMS := $(filter-out $(RESERVED),$(sort $(basename $(notdir $(LC_SRCS)))))

# Break collisions by latest mtime first, then letter -> CF / digits-only -> LC.
SHARED := $(filter $(CF_PROBLEMS),$(LC_PROBLEMS))
CF_ONLY := $(if $(SHARED),$(shell \
	for p in $(SHARED); do \
		cf=$$(ls -t $(CF_DIR)/$$p.c $(CF_DIR)/$$p.cpp $(CF_DIR)/$$p.rs 2>/dev/null | head -n 1); \
		lc=$$(ls -t $(LC_DIR)/$$p.c $(LC_DIR)/$$p.cpp $(LC_DIR)/$$p.rs 2>/dev/null | head -n 1); \
		if [ "$$cf" -nt "$$lc" ]; then \
			echo "$$p"; \
		elif [ ! "$$lc" -nt "$$cf" ] && printf '%s' "$$p" | grep -q '[A-Za-z]'; then \
			echo "$$p"; \
		fi; \
	done))
LC_ONLY     := $(filter-out $(CF_ONLY),$(SHARED))
CF_PROBLEMS := $(filter-out $(LC_ONLY),$(CF_PROBLEMS))
LC_PROBLEMS := $(filter-out $(CF_ONLY),$(LC_PROBLEMS))

LATEST_SRC := $(if $(SRCS),$(shell ls -t $(SRCS) | head -n 1))
LATEST     := $(basename $(notdir $(LATEST_SRC)))

CF_SRC      = $(firstword $(wildcard $(CF_DIR)/$*.cpp $(CF_DIR)/$*.c $(CF_DIR)/$*.rs))
LC_SRC      = $(firstword $(wildcard $(LC_DIR)/$*.cpp $(LC_DIR)/$*.c $(LC_DIR)/$*.rs))
MAIN_RE     := ^[[:space:]]*(int[[:space:]]+main|fn[[:space:]]+main)[[:space:]]*\(
SOLUTION_RE := ^[[:space:]]*(pub[[:space:]]+)?struct[[:space:]]+Solution[[:space:]]*;

# Drop main() (and rust's `struct Solution;`) when copying Leetcode files.
define COPY_TO_CLIPBOARD
set -e; \
	case "$(1)" in \
		$(LC_DIR)/*.rs) content=$$(awk '/$(MAIN_RE)/{exit} /$(SOLUTION_RE)/{next} !s && /^[[:space:]]*$$/{next} {s=1; print}' "$(1)") ;; \
		$(LC_DIR)/*)    content=$$(awk '/$(MAIN_RE)/{exit} {print}' "$(1)") ;; \
		*)              content=$$(cat "$(1)") ;; \
	esac; \
	if command -v wl-copy >/dev/null 2>&1; then \
		printf '%s\n' "$$content" | wl-copy; \
	elif command -v xclip >/dev/null 2>&1; then \
		printf '%s\n' "$$content" | xclip -selection clipboard; \
	elif command -v xsel >/dev/null 2>&1; then \
		printf '%s\n' "$$content" | xsel --clipboard --input; \
	else \
		printf "\nError: no clipboard tool found (wl-copy, xclip, xsel)\n" >&2; \
		exit 1; \
	fi; \
	printf "\nCopied %s to clipboard.\n" "$(1)"
endef

.PHONY: all fetch rand clean no-sources $(CF_PROBLEMS) $(LC_PROBLEMS)

all: $(if $(LATEST),$(LATEST),no-sources)

# Codeforces: compile, run tests from input.txt (or stdin), copy if checked tests pass.
$(CF_PROBLEMS): %: $(OUT_DIR)/$(CF_DIR)/%
	@rc=0; python3 cf.py run ./$< $(INPUT) || rc=$$?; \
	if [ $$rc -eq 0 ]; then \
		$(call COPY_TO_CLIPBOARD,$(CF_SRC)); \
	elif [ $$rc -ne 2 ]; then \
		exit $$rc; \
	fi

$(OUT_DIR)/$(CF_DIR)/%: $(CF_DIR)/%.cpp | $(OUT_DIR)/$(CF_DIR)
	$(CXX) $(CXXFLAGS) $< -o $@

$(OUT_DIR)/$(CF_DIR)/%: $(CF_DIR)/%.c | $(OUT_DIR)/$(CF_DIR)
	$(CC) $(CFLAGS) $< -o $@ -lm

$(OUT_DIR)/$(CF_DIR)/%: $(CF_DIR)/%.rs | $(OUT_DIR)/$(CF_DIR)
	$(RUSTC) $(RUSTFLAGS) $< -o $@

# LeetCode: compile-check (and run if main exists), then copy solution to clipboard.
$(LC_PROBLEMS): %: $(OUT_DIR)/$(LC_DIR)/%.o
	@set -e; \
	if grep -qE '$(MAIN_RE)' "$(LC_SRC)"; then \
		bin="$(OUT_DIR)/$(LC_DIR)/$*"; \
		if [ ! -f "$$bin" ] || [ "$<" -nt "$$bin" ]; then \
			case "$(LC_SRC)" in \
				*.cpp) $(CXX) "$<" -o "$$bin" ;; \
				*.c)   $(CC) "$<" -o "$$bin" -lm ;; \
				*.rs)  $(RUSTC) $(RUSTFLAGS) "$(OUT_DIR)/$(LC_DIR)/$*.rs" -o "$$bin" ;; \
			esac; \
		fi; \
		"./$$bin"; \
	fi
	@$(call COPY_TO_CLIPBOARD,$(LC_SRC))

$(OUT_DIR)/$(LC_DIR)/%.o: $(LC_DIR)/%.cpp $(LC_DIR)/lc.h | $(OUT_DIR)/$(LC_DIR)
	$(CXX) $(CXXFLAGS) -include $(LC_DIR)/lc.h -c $< -o $@

$(OUT_DIR)/$(LC_DIR)/%.o: $(LC_DIR)/%.c $(LC_DIR)/lc.h | $(OUT_DIR)/$(LC_DIR)
	$(CC) $(CFLAGS) -include $(LC_DIR)/lc.h -c $< -o $@

$(OUT_DIR)/$(LC_DIR)/%.o: $(LC_DIR)/%.rs | $(OUT_DIR)/$(LC_DIR)
	@if grep -qE '$(SOLUTION_RE)' "$<"; then \
		printf 'include!("%s");\n' "$(abspath $<)" > $(OUT_DIR)/$(LC_DIR)/$*.rs; \
	else \
		printf 'pub struct Solution;\ninclude!("%s");\n' "$(abspath $<)" > $(OUT_DIR)/$(LC_DIR)/$*.rs; \
	fi
	@if grep -qE '$(MAIN_RE)' "$<"; then \
		$(RUSTC) $(RUSTFLAGS) --emit=metadata $(OUT_DIR)/$(LC_DIR)/$*.rs -o $@; \
	else \
		$(RUSTC) $(RUSTFLAGS) --crate-type lib --emit=metadata $(OUT_DIR)/$(LC_DIR)/$*.rs -o $@; \
	fi

fetch:
	@python3 cf.py fetch $(INPUT)

new:
	@printf "1) c\n2) cpp\n3) rs\nLanguage: "; \
	read -r choice || exit 1; \
	case "$$choice" in \
		1) ext=c ;; \
		2) ext=cpp ;; \
		3) ext=rs ;; \
		*) echo "Invalid choice: $$choice" >&2; exit 1 ;; \
	esac; \
	python3 rand.py -c -f "$$ext" $(FROM)

$(OUT_DIR)/$(CF_DIR) $(OUT_DIR)/$(LC_DIR):
	mkdir -p $@

no-sources:
	@echo "Error: no source files (.c, .cpp, .rs) found in $(CF_DIR)/ or $(LC_DIR)/" >&2
	@exit 1

clean:
	rm -rf $(OUT_DIR)
