import argparse
from typing import List
from tabulate import tabulate
from . import github_client as gh

def print_table(rows: List[dict], fields: List[str]) -> None:
    if not rows:
        print("No results.")
        return
    print(tabulate([{k: r.get(k) for k in fields} for r in rows], headers="keys"))

def list_user(args):
    repos = [gh.select_repo_fields(r) for r in gh.list_user_repos(args.username, args.api_sort, args.order, args.per_page)]
    if args.local_sort:
        repos = gh.local_sort(repos, args.local_sort, reverse=(args.order=="desc"))
    if args.limit:
        repos = repos[:args.limit]
    print_table(repos, ["name","stargazers_count","forks_count","open_issues_count","updated_at","html_url"])

def list_org(args):
    repos = [gh.select_repo_fields(r) for r in gh.list_org_repos(args.org, args.api_sort, args.order, args.per_page)]
    if args.local_sort:
        repos = gh.local_sort(repos, args.local_sort, reverse=(args.order=="desc"))
    if args.limit:
        repos = repos[:args.limit]
    print_table(repos, ["name","stargazers_count","forks_count","open_issues_count","pushed_at","html_url"])

def search(args):
    repos = [gh.select_repo_fields(r) for r in gh.search_repositories(args.query, args.api_sort, args.order, args.per_page)]
    if args.local_sort:
        repos = gh.local_sort(repos, args.local_sort, reverse=(args.order=="desc"))
    if args.limit:
        repos = repos[:args.limit]
    print_table(repos, ["full_name","stargazers_count","forks_count","open_issues_count","updated_at","html_url","language"])

def main():
    p = argparse.ArgumentParser(description="GitHub REST API consumer — sorting demo (no frontend)")
    sub = p.add_subparsers(dest="cmd", required=True)

    # common sort args
    def add_sort_args(sp):
        sp.add_argument("--api-sort", default=None, help="Server-side sort field (per endpoint). E.g., created|updated|pushed|full_name (repos) or stars|forks|help-wanted-issues|updated (search)")
        sp.add_argument("--local-sort", default=None, help="Client-side sort field. E.g., stargazers_count|forks_count|open_issues_count")
        sp.add_argument("--order", default="desc", choices=["asc","desc"], help="Sort order")
        sp.add_argument("--per-page", type=int, default=50, help="Items per page (API pagination)")
        sp.add_argument("--limit", type=int, default=20, help="Limit results after pagination")

    sp1 = sub.add_parser("list-user-repos", help="List repositories for a user")
    sp1.add_argument("username")
    add_sort_args(sp1)
    sp1.set_defaults(func=list_user)

    sp2 = sub.add_parser("list-org-repos", help="List repositories for an organization")
    sp2.add_argument("org")
    add_sort_args(sp2)
    sp2.set_defaults(func=list_org)

    sp3 = sub.add_parser("search-repos", help="Search repositories")
    sp3.add_argument("query")
    add_sort_args(sp3)
    sp3.set_defaults(func=search)

    args = p.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
