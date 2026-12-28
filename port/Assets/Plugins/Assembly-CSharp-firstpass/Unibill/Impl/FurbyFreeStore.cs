using System;
using System.Collections.Generic;

namespace Unibill.Impl
{
	// Written for the port. Takes the place of Apple's store, which no longer sells the game's items.
	// Every item is free and every purchase succeeds at once. The Furby Boom Revived server then
	// checks the receipt, as the original server did.
	public class FurbyFreeStore : IStoreKitPlugin
	{
		private readonly UnibillConfiguration config;

		private AppleAppStoreBillingService callback;

		public FurbyFreeStore(UnibillConfiguration config)
		{
			this.config = config;
		}

		public void initialise(AppleAppStoreBillingService callback)
		{
			this.callback = callback;
		}

		public bool storeKitPaymentsAvailable()
		{
			return true;
		}

		public void storeKitRequestProductData(string productIdentifiers, string[] productIds)
		{
			Dictionary<string, object> products = new Dictionary<string, object>();
			foreach (PurchasableItem item in config.AllPurchasableItems)
			{
				Dictionary<string, object> product = new Dictionary<string, object>();
				product.Add("price", "$0.00");
				product.Add("localizedTitle", item.name);
				product.Add("localizedDescription", item.description);
				products.Add(item.LocalId, product);
			}
			callback.onProductListReceived(products.toJson());
		}

		public void storeKitPurchaseProduct(string productId)
		{
			Dictionary<string, object> purchase = new Dictionary<string, object>();
			purchase.Add("productId", productId);
			purchase.Add("receipt", "furbyboomrevived:" + productId + ":" + Guid.NewGuid());
			callback.onPurchaseSucceeded(purchase.toJson());
		}

		// There is no account to restore from. Purchases stay in the app's own data, and buying again is free.
		public void storeKitRestoreTransactions()
		{
			callback.onTransactionsRestoredSuccess();
		}
	}
}
