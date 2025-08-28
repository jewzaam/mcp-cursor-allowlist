# Generated-by: Cursor (claude-4-sonnet)
# Python Template Project Makefile
# =================================

# Include common variables first
include make/common.mk

# Include modular makefiles
include make/env.mk
include make/test.mk
include make/lint.mk
include make/mcp.mk

.DEFAULT_GOAL := help
.PHONY: help

help: ## Display this help message
	@echo "Python Template Project"
	@echo "======================="
	@echo ""
	@echo "Available targets:"
	@echo ""
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# Temporary test target for MCP server
.PHONY: test-mcp-temp
test-mcp-temp: requirements-dev  ## Test the MCP server (temporary target)
	$(call log-info,Testing MCP server...)
	$(VENV_PYTHON) scripts/test_mcp_client.py