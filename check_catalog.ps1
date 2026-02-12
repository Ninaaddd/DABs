# check_catalog.ps1
param(
    [string]$CatalogName,
    [string]$Profile
)

Write-Host "Checking if catalog '$CatalogName' exists using profile '$Profile'..."

# Check if catalog exists
$catalog = databricks catalogs get $CatalogName --profile $Profile 2>$null

if ($LASTEXITCODE -eq 0) {
    Write-Host "Catalog '$CatalogName' already exists."
} else {
    Write-Host "Catalog '$CatalogName' not found. Creating it using Default Storage..."
    
    # FIX: Explicitly tell Databricks to use the workspace's default storage
    # If your CLI version is recent, it supports the managed-location or simple creation
    # In some regions/versions, the API requires the storage to be set to "" to trigger default
    databricks catalogs create $CatalogName --comment "Auto-created by DABs" --profile $Profile
    
    # IF THE ABOVE STILL FAILS with the root error, use this 'labs' command which is smarter:
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Standard create failed, trying via SQL command..."
        databricks query "CREATE CATALOG IF NOT EXISTS $CatalogName" --profile $Profile
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Successfully created catalog '$CatalogName'."
    } else {
        Write-Error "Failed to create catalog. You may need to create the catalog ONCE manually in the UI to initialize default storage for your account."
        exit 1
    }
}