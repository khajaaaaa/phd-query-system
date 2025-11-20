"""
QuerySystem is the implementation for querying structured and unstructured data
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Tuple, Optional


class QuerySystem:
    
    
    def __init__(self, data_dir: str = 'data'):
        """
        Initialize the query system by loading all data into memory
        
        Args:
            data_dir: Path to directory containing CSV files and product_reviews folder
        """
        self.data_dir = Path(data_dir)
        
        # Load structured data
        print("Loading structured data...")
        self.products_df = pd.read_csv(self.data_dir / 'products.csv')
        self.assemblies_df = pd.read_csv(self.data_dir / 'assemblies.csv')
        self.parts_df = pd.read_csv(self.data_dir / 'parts.csv')
        self.suppliers_df = pd.read_csv(self.data_dir / 'suppliers.csv')
        self.part_supplier_df = pd.read_csv(self.data_dir / 'part_supplier_mapping.csv')
        
        # Load reviews
        print("Loading product reviews...")
        self.reviews = self._load_reviews()
        
        print(f"✓ Loaded: {len(self.products_df)} products, {len(self.parts_df)} parts, "
              f"{len(self.suppliers_df)} suppliers, {len(self.reviews)} reviews")
    
    def _load_reviews(self) -> Dict[str, str]:
        """
        Load all product review markdown files
        
        Returns:
            Dictionary mapping product names to review content
        """
        reviews = {}
        review_dir = self.data_dir / 'product_reviews'
        
        if not review_dir.exists():
            return reviews
        
        for review_file in review_dir.glob('*.md'):
            # Extract product name from filename (e.g., "malmo_desk_reviews.md" -> "Malmö Desk")
            product_name = review_file.stem.replace('_reviews', '').replace('_', ' ').title()
            
            with open(review_file, 'r', encoding='utf-8') as f:
                reviews[product_name] = f.read()
        
        return reviews
    
    def _normalize_product_name(self, name: str) -> str:
        """
        Normalize product name for matching (handle special characters)
        
        Args:
            name: Product name to normalize
            
        Returns:
            Normalized product name
        """
        normalized = name.lower().replace('ö', 'o').replace('å', 'a').replace('ä', 'a')
        
        # Try to find matching product
        for product_name in self.products_df['product_name']:
            product_normalized = product_name.lower().replace('ö', 'o').replace('å', 'a').replace('ä', 'a')
            if normalized in product_normalized or product_normalized in normalized:
                return product_name
        
        return name  
    
    def list_products(self) -> Tuple[pd.DataFrame, List[str]]:
        """
        List all products in the catalog
        
        Returns:
            Tuple of (products DataFrame, trace list)
        """
        trace = [
            "Query: List all products",
            f"Result: Found {len(self.products_df)} products"
        ]
        
        return self.products_df, trace
    
    def get_product_reviews(self, product_name: str) -> Tuple[Optional[str], List[str]]:
        """
        Get customer reviews for a specific product
        
        Args:
            product_name: Name of the product
            
        Returns:
            Tuple of (review content, trace list)
        """
        trace = [f"Query: Get reviews for '{product_name}'"]
        
        normalized_name = self._normalize_product_name(product_name)
        trace.append(f"Normalized product name: '{normalized_name}'")
        
        # Search reviews
        for review_product, content in self.reviews.items():
            review_normalized = review_product.lower().replace('ö', 'o').replace('å', 'a').replace('ä', 'a')
            search_normalized = normalized_name.lower().replace('ö', 'o').replace('å', 'a').replace('ä', 'a')
            
            if search_normalized in review_normalized or review_normalized in search_normalized:
                trace.append(f"Found review file: {review_product}")
                trace.append(f"Review length: {len(content)} characters")
                return content, trace
        
        trace.append("No reviews found for this product")
        return None, trace
    
    def get_suppliers_for_product(self, product_name: str) -> Tuple[pd.DataFrame, List[str]]:
        """
        Get all suppliers that provide parts for a given product (multi-hop query)
        
        Args:
            product_name: Name of the product
            
        Returns:
            Tuple of (suppliers DataFrame, trace list showing all steps)
        """
        trace = [f"Query: Get suppliers for '{product_name}'"]
        
        # Step 1: Find the product
        product = self.products_df[self.products_df['product_name'] == product_name]
        if len(product) == 0:
            # Try normalized name
            normalized_name = self._normalize_product_name(product_name)
            product = self.products_df[self.products_df['product_name'] == normalized_name]
        
        if len(product) == 0:
            trace.append(f"ERROR: Product '{product_name}' not found")
            return pd.DataFrame(), trace
        
        product_id = product.iloc[0]['product_id']
        trace.append(f"Step 1: Found product '{product.iloc[0]['product_name']}' (ID: {product_id})")
        
        # Step 2: Find assemblies for this product
        product_assemblies = self.assemblies_df[self.assemblies_df['product_id'] == product_id]
        assembly_ids = product_assemblies['assembly_id'].tolist()
        trace.append(f"Step 2: Found {len(product_assemblies)} assemblies")
        
        # Step 3: Find parts in these assemblies
        product_parts = self.parts_df[self.parts_df['assembly_id'].isin(assembly_ids)]
        part_ids = product_parts['part_id'].tolist()
        trace.append(f"Step 3: Found {len(product_parts)} parts across all assemblies")
        
        # Step 4: Find part-supplier mappings
        mappings = self.part_supplier_df[self.part_supplier_df['part_id'].isin(part_ids)]
        supplier_ids = mappings['supplier_id'].unique().tolist()
        trace.append(f"Step 4: Found {len(mappings)} part-supplier mappings")
        
        # Step 5: Get supplier details
        suppliers = self.suppliers_df[self.suppliers_df['supplier_id'].isin(supplier_ids)]
        trace.append(f"Step 5: Found {len(suppliers)} unique suppliers")
        
        return suppliers, trace
    
    def get_product_info(self, product_name: str) -> Tuple[Dict, List[str]]:
        """
        Get complete information about a product (hybrid query: structured + unstructured)
        
        Args:
            product_name: Name of the product
            
        Returns:
            Tuple of (info dict, trace list)
        """
        trace = [f"Query: Get complete info for '{product_name}'"]
        
        # Get structured data
        product = self.products_df[self.products_df['product_name'] == product_name]
        if len(product) == 0:
            normalized_name = self._normalize_product_name(product_name)
            product = self.products_df[self.products_df['product_name'] == normalized_name]
        
        if len(product) == 0:
            trace.append(f"ERROR: Product '{product_name}' not found")
            return {}, trace
        
        trace.append("Retrieved product details from catalog")
        
        # Get suppliers
        suppliers, supplier_trace = self.get_suppliers_for_product(product_name)
        trace.extend(supplier_trace[1:])  # Skip duplicate query line
        
        # Get reviews
        reviews, review_trace = self.get_product_reviews(product_name)
        trace.extend(review_trace[1:])  # Skip duplicate query line
        
        info = {
            'product': product.to_dict('records')[0],
            'suppliers': suppliers.to_dict('records'),
            'reviews': reviews,
            'num_suppliers': len(suppliers)
        }
        
        return info, trace


def print_trace(trace: List[str]):
    """Helper function to print query trace"""
    print("\n" + "="*60)
    print("QUERY TRACE")
    print("="*60)
    for step in trace:
        print(step)
    print("="*60 + "\n")
