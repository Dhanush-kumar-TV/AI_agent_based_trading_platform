
from database import get_db_context
from models.paper_trading import PaperAccount, PaperPosition

def inspect():
    with get_db_context() as db:
        accounts = db.query(PaperAccount).all()
        print(f"Found {len(accounts)} accounts:")
        for acc in accounts:
            pos_count = db.query(PaperPosition).filter_by(account_id=acc.id).count()
            print(f"ID: {acc.id} | Name: '{acc.account_name}' | Balance: {acc.current_balance} | Positions: {pos_count}")

if __name__ == "__main__":
    inspect()
