"""Default AI-tell flags for cover-letter prose.

Terms are matched as whole words, with common suffixes (delve -> delved, delving).
Each hint is the fix direction Claude applies when rewriting. Users add to or
remove from these lists in me/config.toml [writing]; see docs/config-reference.toml.
"""

DEFAULT_WORDS = (
    ("passionate", "Describe the specific thing that draws you; cut the enthusiasm word."),
    ("thrilled", "Describe the specific thing that draws you; cut the enthusiasm word."),
    ("excited", "Describe the specific thing that draws you; cut the enthusiasm word."),
    ("delve", "Rephrase; humans rarely use it in professional prose."),
    ("tapestry", "Cut the metaphor; say the thing directly."),
    ("landscape", "If metaphorical, cut it and say the thing directly."),
    ("robust", "Name the actual quality: reliable, high-throughput, battle-tested."),
    ("seamless", "Name what makes it smooth, or cut the adjective."),
    ("streamline", "Name the specific efficiency gain."),
    ("leverage", "As a verb, use 'use' or 'apply'."),
    ("nuanced", "Usually deletable; otherwise name the stakes concretely."),
    ("pivotal", "Usually deletable; otherwise name the stakes concretely."),
    ("crucial", "Usually deletable; otherwise name the stakes concretely."),
    ("vital", "Usually deletable; otherwise name the stakes concretely."),
    ("significant", "Replace a vague intensifier with a number or comparison."),
    ("honed", "Use 'built', 'developed', or 'wrote'."),
    ("crafted", "Use 'built', 'developed', or 'wrote'."),
    ("demonstrated", "As an adjective, try 'track record of' and name the record."),
    ("journey", "For a career arc, name the arc or just say 'career'."),
    ("innovative", "Cut it, or say what actually changed."),
    ("transformative", "Cut it, or say what actually changed."),
    ("impactful", "Cut it, or say what actually changed."),
    ("genuinely", "Usually an intensifier stacked on another adjective; remove it."),
)

DEFAULT_PHRASES = (
    ("Moreover,", "Rewrite without the transition word."),
    ("Furthermore,", "Rewrite without the transition word."),
    ("Additionally,", "Rewrite without the transition word."),
    ("It is worth noting", "Cut the preamble; make the point."),
    ("It is important to note", "Cut the preamble; make the point."),
    ("exactly the kind of", "Rewrite the closer with a specific, concrete reason."),
    ("I would welcome the chance to", "Say it more directly."),
    ("I look forward to discussing", "Close with a specific, concrete reason instead of a stock sign-off."),
    ("proven track record", "Name the actual record."),
    ("I am passionate about", "Cut the enthusiasm; let the content carry it."),
    ("I am excited to", "Cut the enthusiasm; let the content carry it."),
)
