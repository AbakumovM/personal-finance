from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.application.accounts.dto.account_dto import CreateAccountDTO, UpdateAccountDTO
from src.application.accounts.use_cases.account_use_cases import (
    CreateAccountUseCase,
    DeleteAccountUseCase,
    GetAccountUseCase,
    GetUserAccountsUseCase,
    UpdateAccountUseCase,
)
from src.domain.auth.entities.user import User
from src.presentation.api.v1.dependencies.account_dependencies import (
    get_account_use_case,
    get_create_account_use_case,
    get_delete_account_use_case,
    get_update_account_use_case,
    get_user_accounts_use_case,
)
from src.presentation.api.v1.dependencies.auth_dependencies import get_current_user
from src.presentation.schemas.accounts.account import (
    AccountCreateRequest,
    AccountResponse,
    AccountUpdateRequest,
)

router = APIRouter(prefix="/accounts")


@router.post("/", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account: AccountCreateRequest,
    use_case: CreateAccountUseCase = Depends(get_create_account_use_case),
    user: User = Depends(get_current_user),
) -> AccountResponse:
    dto = CreateAccountDTO(**account.model_dump())
    result = await use_case.execute(user.id, dto)
    return AccountResponse.model_validate(result)


@router.get("/", response_model=list[AccountResponse], status_code=status.HTTP_200_OK)
async def get_user_accounts(
    use_case: GetUserAccountsUseCase = Depends(get_user_accounts_use_case),
    user: User = Depends(get_current_user),
) -> list[AccountResponse]:
    result = await use_case.execute(user.id)
    return [AccountResponse.model_validate(account) for account in result]


@router.get("/{account_id}", response_model=AccountResponse, status_code=status.HTTP_200_OK)
async def get_account(
    account_id: UUID,
    use_case: GetAccountUseCase = Depends(get_account_use_case),
    user: User = Depends(get_current_user),
) -> AccountResponse:
    result = await use_case.execute(user.id, account_id)
    return AccountResponse.model_validate(result)


@router.put("/{account_id}", response_model=AccountResponse, status_code=status.HTTP_200_OK)
async def update_account(
    account_id: UUID,
    account_update: AccountUpdateRequest,
    use_case: UpdateAccountUseCase = Depends(get_update_account_use_case),
    user: User = Depends(get_current_user),
) -> AccountResponse:
    dto = UpdateAccountDTO(**account_update.model_dump())
    result = await use_case.execute(user.id, account_id, dto)
    return AccountResponse.model_validate(result)


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    account_id: UUID,
    use_case: DeleteAccountUseCase = Depends(get_delete_account_use_case),
    user: User = Depends(get_current_user),
) -> None:
    await use_case.execute(user.id, account_id)
