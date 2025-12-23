from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
import asyncpg

from ...schemas.kam_plan import (
    Pillar, PillarCreate, PillarUpdate,
    Diagnostic, DiagnosticCreate, DiagnosticUpdate,
    Pain, PainCreate, PainUpdate,
    Stakeholder, StakeholderCreate, StakeholderUpdate,
    WalletShareLine, WalletShareLineCreate, WalletShareLineUpdate,
    KAMAction, KAMActionCreate, KAMActionUpdate,
    Risk, RiskCreate, RiskUpdate,
    Competitor, CompetitorCreate, CompetitorUpdate,
)
from ...schemas.user import User
from ...repositories import (
    AccountRepository,
    KAMPlanRepository,
    DiagnosticRepository,
    PainRepository,
    StakeholderRepository,
    WalletShareRepository,
    KAMActionRepository,
    RiskRepository,
    CompetitorRepository,
)
from .deps import get_current_active_user, get_db_pool

router = APIRouter()


async def verify_account_access(
    account_id: int, current_user: User, pool: asyncpg.Pool
):
    account_repo = AccountRepository(pool)
    account = await account_repo.get_by_id(account_id, current_user.org_id)
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )
    
    if current_user.role == "kam" and account["user_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return account


@router.get("/{account_id}/pillars", response_model=List[Pillar])
async def get_pillars(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMPlanRepository(pool)
    pillars = await repo.get_pillars_by_account(account_id, current_user.org_id)
    
    result = []
    for p in pillars:
        pillar_with_items = await repo.get_pillar_with_items(p['id'], current_user.org_id)
        result.append(pillar_with_items)
    
    return result


@router.post("/{account_id}/pillars", response_model=Pillar, status_code=status.HTTP_201_CREATED)
async def create_pillar(
    account_id: int,
    pillar_data: PillarCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMPlanRepository(pool)
    pillar = await repo.create_pillar(
        account_id=account_id,
        org_id=current_user.org_id,
        **pillar_data.model_dump()
    )
    
    return pillar


@router.put("/{account_id}/pillars/{pillar_id}", response_model=Pillar)
async def update_pillar(
    account_id: int,
    pillar_id: int,
    pillar_data: PillarUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMPlanRepository(pool)
    existing = await repo.get_by_id(pillar_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pillar not found"
        )
    
    pillar = await repo.update_pillar(
        pillar_id=pillar_id,
        org_id=current_user.org_id,
        **pillar_data.model_dump(exclude_unset=True)
    )
    
    return pillar


@router.delete("/{account_id}/pillars/{pillar_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pillar(
    account_id: int,
    pillar_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMPlanRepository(pool)
    existing = await repo.get_by_id(pillar_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pillar not found"
        )
    
    await repo.delete(pillar_id, current_user.org_id)


@router.get("/{account_id}/diagnostic", response_model=Diagnostic)
async def get_diagnostic(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = DiagnosticRepository(pool)
    diagnostic = await repo.get_with_pains(account_id, current_user.org_id)
    
    if not diagnostic:
        return Diagnostic(
            id=0,
            account_id=account_id,
            org_id=current_user.org_id
        )
    
    return diagnostic


@router.put("/{account_id}/diagnostic", response_model=Diagnostic)
async def update_diagnostic(
    account_id: int,
    diagnostic_data: DiagnosticUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = DiagnosticRepository(pool)
    diagnostic = await repo.create_or_update(
        account_id=account_id,
        org_id=current_user.org_id,
        **diagnostic_data.model_dump(exclude_unset=True)
    )
    
    return diagnostic


@router.get("/{account_id}/diagnostic/pains", response_model=List[Pain])
async def get_pains(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    diag_repo = DiagnosticRepository(pool)
    diagnostic = await diag_repo.get_by_account(account_id, current_user.org_id)
    
    if not diagnostic:
        return []
    
    pain_repo = PainRepository(pool)
    return await pain_repo.get_by_diagnostic(diagnostic['id'], current_user.org_id)


@router.post("/{account_id}/diagnostic/pains", response_model=Pain, status_code=status.HTTP_201_CREATED)
async def create_pain(
    account_id: int,
    pain_data: PainCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    diag_repo = DiagnosticRepository(pool)
    diagnostic = await diag_repo.get_by_account(account_id, current_user.org_id)
    
    if not diagnostic:
        diagnostic = await diag_repo.create_or_update(
            account_id=account_id,
            org_id=current_user.org_id
        )
    
    pain_repo = PainRepository(pool)
    pain = await pain_repo.create(
        diagnostic_id=diagnostic['id'],
        org_id=current_user.org_id,
        **pain_data.model_dump()
    )
    
    return pain


@router.put("/{account_id}/diagnostic/pains/{pain_id}", response_model=Pain)
async def update_pain(
    account_id: int,
    pain_id: int,
    pain_data: PainUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    pain_repo = PainRepository(pool)
    existing = await pain_repo.get_by_id(pain_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pain not found"
        )
    
    pain = await pain_repo.update(
        pain_id=pain_id,
        org_id=current_user.org_id,
        **pain_data.model_dump(exclude_unset=True)
    )
    
    return pain


@router.delete("/{account_id}/diagnostic/pains/{pain_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pain(
    account_id: int,
    pain_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    pain_repo = PainRepository(pool)
    existing = await pain_repo.get_by_id(pain_id, current_user.org_id)
    
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pain not found"
        )
    
    await pain_repo.delete(pain_id, current_user.org_id)


@router.get("/{account_id}/stakeholders", response_model=List[Stakeholder])
async def get_stakeholders(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = StakeholderRepository(pool)
    return await repo.get_by_account(account_id, current_user.org_id)


@router.post("/{account_id}/stakeholders", response_model=Stakeholder, status_code=status.HTTP_201_CREATED)
async def create_stakeholder(
    account_id: int,
    stakeholder_data: StakeholderCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = StakeholderRepository(pool)
    stakeholder = await repo.create(
        account_id=account_id,
        org_id=current_user.org_id,
        **stakeholder_data.model_dump()
    )
    
    return stakeholder


@router.put("/{account_id}/stakeholders/{stakeholder_id}", response_model=Stakeholder)
async def update_stakeholder(
    account_id: int,
    stakeholder_id: int,
    stakeholder_data: StakeholderUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = StakeholderRepository(pool)
    existing = await repo.get_by_id(stakeholder_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stakeholder not found"
        )
    
    stakeholder = await repo.update(
        stakeholder_id=stakeholder_id,
        org_id=current_user.org_id,
        **stakeholder_data.model_dump(exclude_unset=True)
    )
    
    return stakeholder


@router.delete("/{account_id}/stakeholders/{stakeholder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_stakeholder(
    account_id: int,
    stakeholder_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = StakeholderRepository(pool)
    existing = await repo.get_by_id(stakeholder_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stakeholder not found"
        )
    
    await repo.delete(stakeholder_id, current_user.org_id)


@router.get("/{account_id}/wallet-share", response_model=List[WalletShareLine])
async def get_wallet_share(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = WalletShareRepository(pool)
    return await repo.get_by_account(account_id, current_user.org_id)


@router.post("/{account_id}/wallet-share", response_model=WalletShareLine, status_code=status.HTTP_201_CREATED)
async def create_wallet_share_line(
    account_id: int,
    line_data: WalletShareLineCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = WalletShareRepository(pool)
    line = await repo.create(
        account_id=account_id,
        org_id=current_user.org_id,
        **line_data.model_dump()
    )
    
    return line


@router.put("/{account_id}/wallet-share/{line_id}", response_model=WalletShareLine)
async def update_wallet_share_line(
    account_id: int,
    line_id: int,
    line_data: WalletShareLineUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = WalletShareRepository(pool)
    existing = await repo.get_by_id(line_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet share line not found"
        )
    
    line = await repo.update(
        line_id=line_id,
        org_id=current_user.org_id,
        **line_data.model_dump(exclude_unset=True)
    )
    
    return line


@router.delete("/{account_id}/wallet-share/{line_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_wallet_share_line(
    account_id: int,
    line_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = WalletShareRepository(pool)
    existing = await repo.get_by_id(line_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet share line not found"
        )
    
    await repo.delete(line_id, current_user.org_id)


@router.get("/{account_id}/actions", response_model=List[KAMAction])
async def get_actions(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMActionRepository(pool)
    return await repo.get_by_account(account_id, current_user.org_id)


@router.post("/{account_id}/actions", response_model=KAMAction, status_code=status.HTTP_201_CREATED)
async def create_action(
    account_id: int,
    action_data: KAMActionCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMActionRepository(pool)
    action = await repo.create(
        account_id=account_id,
        org_id=current_user.org_id,
        **action_data.model_dump()
    )
    
    return action


@router.put("/{account_id}/actions/{action_id}", response_model=KAMAction)
async def update_action(
    account_id: int,
    action_id: int,
    action_data: KAMActionUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMActionRepository(pool)
    existing = await repo.get_by_id(action_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action not found"
        )
    
    action = await repo.update(
        action_id=action_id,
        org_id=current_user.org_id,
        **action_data.model_dump(exclude_unset=True)
    )
    
    return action


@router.delete("/{account_id}/actions/{action_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_action(
    account_id: int,
    action_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = KAMActionRepository(pool)
    existing = await repo.get_by_id(action_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action not found"
        )
    
    await repo.delete(action_id, current_user.org_id)


@router.get("/{account_id}/risks", response_model=List[Risk])
async def get_risks(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = RiskRepository(pool)
    return await repo.get_by_account(account_id, current_user.org_id)


@router.post("/{account_id}/risks", response_model=Risk, status_code=status.HTTP_201_CREATED)
async def create_risk(
    account_id: int,
    risk_data: RiskCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = RiskRepository(pool)
    risk = await repo.create(
        account_id=account_id,
        org_id=current_user.org_id,
        **risk_data.model_dump()
    )
    
    return risk


@router.put("/{account_id}/risks/{risk_id}", response_model=Risk)
async def update_risk(
    account_id: int,
    risk_id: int,
    risk_data: RiskUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = RiskRepository(pool)
    existing = await repo.get_by_id(risk_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Risk not found"
        )
    
    risk = await repo.update(
        risk_id=risk_id,
        org_id=current_user.org_id,
        **risk_data.model_dump(exclude_unset=True)
    )
    
    return risk


@router.delete("/{account_id}/risks/{risk_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_risk(
    account_id: int,
    risk_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = RiskRepository(pool)
    existing = await repo.get_by_id(risk_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Risk not found"
        )
    
    await repo.delete(risk_id, current_user.org_id)


@router.get("/{account_id}/competitors", response_model=List[Competitor])
async def get_competitors(
    account_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = CompetitorRepository(pool)
    return await repo.get_by_account(account_id, current_user.org_id)


@router.post("/{account_id}/competitors", response_model=Competitor, status_code=status.HTTP_201_CREATED)
async def create_competitor(
    account_id: int,
    competitor_data: CompetitorCreate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = CompetitorRepository(pool)
    competitor = await repo.create(
        account_id=account_id,
        org_id=current_user.org_id,
        **competitor_data.model_dump()
    )
    
    return competitor


@router.put("/{account_id}/competitors/{competitor_id}", response_model=Competitor)
async def update_competitor(
    account_id: int,
    competitor_id: int,
    competitor_data: CompetitorUpdate,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = CompetitorRepository(pool)
    existing = await repo.get_by_id(competitor_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Competitor not found"
        )
    
    competitor = await repo.update(
        competitor_id=competitor_id,
        org_id=current_user.org_id,
        **competitor_data.model_dump(exclude_unset=True)
    )
    
    return competitor


@router.delete("/{account_id}/competitors/{competitor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_competitor(
    account_id: int,
    competitor_id: int,
    current_user: User = Depends(get_current_active_user),
    pool: asyncpg.Pool = Depends(get_db_pool)
):
    await verify_account_access(account_id, current_user, pool)
    
    repo = CompetitorRepository(pool)
    existing = await repo.get_by_id(competitor_id, current_user.org_id)
    
    if not existing or existing['account_id'] != account_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Competitor not found"
        )
    
    await repo.delete(competitor_id, current_user.org_id)
