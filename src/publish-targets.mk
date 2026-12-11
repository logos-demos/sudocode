publisher-presets := kdp kdp-7x10 kdp-8.25x11 lulu lulu-7x10 lulu-8.25x11 lulu-8.5x11
paperback-targets := $(foreach preset,$(publisher-presets),$(preset) root-$(preset) user-$(preset))
ebook-targets := ebook root-ebook user-ebook
